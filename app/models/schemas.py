from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, timezone


class Question(BaseModel):
    question_id: str
    text: str
    options: dict[str, str]
    correct_answer: str
    difficulty: float = Field(ge=0.1, le=1.0)
    topic: str
    tags: list[str]


class QuestionOut(BaseModel):
    question_id: str
    text: str
    options: dict[str, str]
    difficulty: float
    topic: str
    tags: list[str]


class ResponseRecord(BaseModel):
    question_id: str
    topic: str
    difficulty: float
    is_correct: bool
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class UserSession(BaseModel):
    session_id: str
    ability_score: float = 0.0
    current_difficulty: float = 0.5
    questions_answered: int = 0
    responses: list[ResponseRecord] = []
    is_complete: bool = False
    study_plan: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class StartSessionResponse(BaseModel):
    session_id: str
    message: str


class NextQuestionResponse(BaseModel):
    session_id: str
    question: QuestionOut
    questions_answered: int
    ability_score: float
    current_difficulty: float


class SubmitAnswerRequest(BaseModel):
    session_id: str
    question_id: str
    answer: str


class SubmitAnswerResponse(BaseModel):
    is_correct: bool
    correct_answer: str
    ability_score: float
    questions_answered: int
    is_complete: bool
    message: str


class SessionResultResponse(BaseModel):
    session_id: str
    ability_score: float
    questions_answered: int
    responses: list[ResponseRecord]
    study_plan: Optional[str]
    is_complete: bool