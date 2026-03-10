import uuid
from datetime import datetime, timezone
from app.models.schemas import UserSession, ResponseRecord


async def create_session(db) -> UserSession:
    session = UserSession(session_id=str(uuid.uuid4()))
    await db.user_sessions.insert_one(session.model_dump())
    return session


async def get_session(db, session_id: str):
    doc = await db.user_sessions.find_one({"session_id": session_id})
    if doc is None:
        return None
    doc.pop("_id", None)
    return UserSession(**doc)


async def update_session(db, session: UserSession) -> None:
    session.updated_at = datetime.now(timezone.utc)
    await db.user_sessions.replace_one(
        {"session_id": session.session_id},
        session.model_dump(),
    )


async def record_response(db, session, record, new_ability, new_difficulty, is_complete, study_plan=None):
    session.responses.append(record)
    session.questions_answered += 1
    session.ability_score = new_ability
    session.current_difficulty = new_difficulty
    session.is_complete = is_complete
    if study_plan is not None:
        session.study_plan = study_plan
    await update_session(db, session)
    return session