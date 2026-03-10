"""
API Routes
==========
GET  /session/start           → create a new session
GET  /session/{id}/next       → get the next adaptive question
POST /session/{id}/submit     → submit an answer
GET  /session/{id}/result     → get final results + study plan
GET  /health                  → health check
"""

from fastapi import APIRouter, HTTPException, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.database import get_db
from app.models.schemas import (
    StartSessionResponse,
    NextQuestionResponse,
    SubmitAnswerRequest,
    SubmitAnswerResponse,
    SessionResultResponse,
    ResponseRecord,
)
from app.services import (
    question_service,
    session_service,
    ai_insights,
    adaptive_algorithm as irt,
)

router = APIRouter()


def _db() -> AsyncIOMotorDatabase:
    return get_db()


# ── Health ─────────────────────────────────────────────────────────────────────

@router.get("/health")
async def health():
    return {"status": "ok"}


# ── Session: start ─────────────────────────────────────────────────────────────

@router.get("/session/start", response_model=StartSessionResponse)
async def start_session(db: AsyncIOMotorDatabase = Depends(_db)):
    """Create a fresh user session. Returns a session_id for all subsequent calls."""
    session = await session_service.create_session(db)
    return StartSessionResponse(
        session_id=session.session_id,
        message="Session started. Call GET /session/{session_id}/next to get your first question.",
    )


# ── Session: next question ─────────────────────────────────────────────────────

@router.get("/session/{session_id}/next", response_model=NextQuestionResponse)
async def get_next_question(session_id: str, db: AsyncIOMotorDatabase = Depends(_db)):
    """Return the next adaptive question for this session."""
    session = await session_service.get_session(db, session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found.")
    if session.is_complete:
        raise HTTPException(status_code=400, detail="Session is already complete. Check /result.")

    # Determine target difficulty window
    low, high = irt.select_target_difficulty(session.ability_score)
    answered_ids = [r.question_id for r in session.responses]

    question = await question_service.get_next_question(db, low, high, answered_ids)
    if question is None:
        raise HTTPException(status_code=404, detail="No more questions available in the pool.")

    return NextQuestionResponse(
        session_id=session_id,
        question=question_service.to_public(question),
        questions_answered=session.questions_answered,
        ability_score=round(session.ability_score, 4),
        current_difficulty=round(session.current_difficulty, 3),
    )


# ── Session: submit answer ─────────────────────────────────────────────────────

@router.post("/session/{session_id}/submit", response_model=SubmitAnswerResponse)
async def submit_answer(
    session_id: str,
    body: SubmitAnswerRequest,
    db: AsyncIOMotorDatabase = Depends(_db),
):
    """Submit the student's answer to a question. Updates ability score via IRT."""
    if session_id != body.session_id:
        raise HTTPException(status_code=400, detail="session_id mismatch in URL vs body.")

    session = await session_service.get_session(db, session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found.")
    if session.is_complete:
        raise HTTPException(status_code=400, detail="Session is already complete.")

    # Fetch the question to verify answer
    question = await question_service.get_question_by_id(db, body.question_id)
    if question is None:
        raise HTTPException(status_code=404, detail="Question not found.")

    is_correct = body.answer.strip().upper() == question.correct_answer.strip().upper()

    # IRT update
    new_ability = irt.update_ability(session.ability_score, question.difficulty, is_correct)
    new_difficulty = irt._theta_to_difficulty(new_ability)
    next_q_count = session.questions_answered + 1
    is_complete = irt.is_test_complete(next_q_count)

    # Generate study plan if test just finished
    study_plan: str | None = None
    responses_so_far = session.responses + [
        ResponseRecord(
            question_id=question.question_id,
            topic=question.topic,
            difficulty=question.difficulty,
            is_correct=is_correct,
        )
    ]
    if is_complete:
        study_plan = await ai_insights.generate_study_plan(new_ability, responses_so_far)

    record = ResponseRecord(
        question_id=question.question_id,
        topic=question.topic,
        difficulty=question.difficulty,
        is_correct=is_correct,
    )

    await session_service.record_response(
        db, session, record, new_ability, new_difficulty, is_complete, study_plan
    )

    msg = "Correct! 🎉" if is_correct else f"Incorrect. The correct answer was {question.correct_answer}."
    if is_complete:
        msg += " Test complete! Check /result for your study plan."

    return SubmitAnswerResponse(
        is_correct=is_correct,
        correct_answer=question.correct_answer,
        ability_score=round(new_ability, 4),
        questions_answered=next_q_count,
        is_complete=is_complete,
        message=msg,
    )


# ── Session: result ────────────────────────────────────────────────────────────

@router.get("/session/{session_id}/result", response_model=SessionResultResponse)
async def get_result(session_id: str, db: AsyncIOMotorDatabase = Depends(_db)):
    """Retrieve final results and AI-generated study plan for a completed session."""
    session = await session_service.get_session(db, session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found.")

    return SessionResultResponse(
        session_id=session.session_id,
        ability_score=round(session.ability_score, 4),
        questions_answered=session.questions_answered,
        responses=session.responses,
        study_plan=session.study_plan,
        is_complete=session.is_complete,
    )
