import random
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.models.schemas import Question, QuestionOut


async def get_next_question(db, difficulty_low, difficulty_high, exclude_ids):
    query = {
        "difficulty": {"$gte": difficulty_low, "$lte": difficulty_high},
        "question_id": {"$nin": exclude_ids},
    }
    count = await db.questions.count_documents(query)
    if count == 0:
        query.pop("difficulty")
        query["question_id"] = {"$nin": exclude_ids}
        count = await db.questions.count_documents(query)
        if count == 0:
            return None

    skip = random.randint(0, max(count - 1, 0))
    doc = await db.questions.find_one(query, skip=skip)
    if doc is None:
        return None
    doc.pop("_id", None)
    return Question(**doc)


def to_public(question: Question) -> QuestionOut:
    return QuestionOut(
        question_id=question.question_id,
        text=question.text,
        options=question.options,
        difficulty=question.difficulty,
        topic=question.topic,
        tags=question.tags,
    )


async def get_question_by_id(db, question_id: str):
    doc = await db.questions.find_one({"question_id": question_id})
    if doc is None:
        return None
    doc.pop("_id", None)
    return Question(**doc)