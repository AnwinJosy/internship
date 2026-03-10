"""
Seed Script
===========
Populates the `questions` collection with 25 GRE-style questions across
Algebra, Geometry, Vocabulary, Reading Comprehension, and Data Analysis.

Usage:
    python scripts/seed_questions.py
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings

QUESTIONS = [
    # ── Algebra (5 questions) ────────────────────────────────────────────────
    {
        "question_id": "alg_001",
        "text": "If 3x + 7 = 22, what is the value of x?",
        "options": {"A": "3", "B": "5", "C": "7", "D": "9"},
        "correct_answer": "B",
        "difficulty": 0.2,
        "topic": "Algebra",
        "tags": ["linear equations", "arithmetic"],
    },
    {
        "question_id": "alg_002",
        "text": "If f(x) = x² - 4x + 4, for which value of x does f(x) = 0?",
        "options": {"A": "0", "B": "2", "C": "4", "D": "-2"},
        "correct_answer": "B",
        "difficulty": 0.35,
        "topic": "Algebra",
        "tags": ["quadratic", "factoring"],
    },
    {
        "question_id": "alg_003",
        "text": "If 2^x = 64, what is the value of x?",
        "options": {"A": "4", "B": "5", "C": "6", "D": "8"},
        "correct_answer": "C",
        "difficulty": 0.45,
        "topic": "Algebra",
        "tags": ["exponents", "powers"],
    },
    {
        "question_id": "alg_004",
        "text": (
            "If the sum of three consecutive even integers is 78, "
            "what is the largest of the three integers?"
        ),
        "options": {"A": "24", "B": "26", "C": "28", "D": "30"},
        "correct_answer": "C",
        "difficulty": 0.55,
        "topic": "Algebra",
        "tags": ["word problems", "consecutive integers"],
    },
    {
        "question_id": "alg_005",
        "text": (
            "For all real numbers x, if (x - 3)² = x² - kx + 9, "
            "what is the value of k?"
        ),
        "options": {"A": "3", "B": "6", "C": "9", "D": "-6"},
        "correct_answer": "B",
        "difficulty": 0.70,
        "topic": "Algebra",
        "tags": ["binomial expansion", "algebraic identity"],
    },
    # ── Geometry (5 questions) ───────────────────────────────────────────────
    {
        "question_id": "geo_001",
        "text": "What is the area of a rectangle with length 8 and width 5?",
        "options": {"A": "13", "B": "26", "C": "40", "D": "80"},
        "correct_answer": "C",
        "difficulty": 0.15,
        "topic": "Geometry",
        "tags": ["area", "rectangle"],
    },
    {
        "question_id": "geo_002",
        "text": (
            "A right triangle has legs of length 6 and 8. "
            "What is the length of its hypotenuse?"
        ),
        "options": {"A": "7", "B": "9", "C": "10", "D": "14"},
        "correct_answer": "C",
        "difficulty": 0.30,
        "topic": "Geometry",
        "tags": ["Pythagorean theorem", "right triangle"],
    },
    {
        "question_id": "geo_003",
        "text": (
            "Circle O has a radius of 5. What is the area of the circle, "
            "rounded to the nearest whole number? (Use π ≈ 3.14)"
        ),
        "options": {"A": "31", "B": "79", "C": "157", "D": "314"},
        "correct_answer": "B",
        "difficulty": 0.40,
        "topic": "Geometry",
        "tags": ["circle", "area"],
    },
    {
        "question_id": "geo_004",
        "text": (
            "In a triangle, two angles measure 45° and 75°. "
            "What is the measure of the third angle?"
        ),
        "options": {"A": "50°", "B": "60°", "C": "70°", "D": "80°"},
        "correct_answer": "B",
        "difficulty": 0.25,
        "topic": "Geometry",
        "tags": ["angles", "triangle"],
    },
    {
        "question_id": "geo_005",
        "text": (
            "A cylinder has a radius of 3 and a height of 7. "
            "What is its volume? (Use π ≈ 3.14)"
        ),
        "options": {"A": "131.9", "B": "188.4", "C": "197.8", "D": "282.6"},
        "correct_answer": "C",
        "difficulty": 0.60,
        "topic": "Geometry",
        "tags": ["volume", "cylinder", "3D shapes"],
    },
    # ── Vocabulary (5 questions) ─────────────────────────────────────────────
    {
        "question_id": "voc_001",
        "text": 'Select the word most similar in meaning to "benevolent".',
        "options": {"A": "malicious", "B": "indifferent", "C": "charitable", "D": "assertive"},
        "correct_answer": "C",
        "difficulty": 0.20,
        "topic": "Vocabulary",
        "tags": ["synonyms", "adjectives"],
    },
    {
        "question_id": "voc_002",
        "text": 'The word "loquacious" most nearly means:',
        "options": {"A": "talkative", "B": "secretive", "C": "logical", "D": "forgetful"},
        "correct_answer": "A",
        "difficulty": 0.45,
        "topic": "Vocabulary",
        "tags": ["GRE vocab", "adjectives"],
    },
    {
        "question_id": "voc_003",
        "text": 'Which word is most opposite in meaning to "ephemeral"?',
        "options": {"A": "brief", "B": "permanent", "C": "fragile", "D": "sudden"},
        "correct_answer": "B",
        "difficulty": 0.55,
        "topic": "Vocabulary",
        "tags": ["antonyms", "GRE vocab"],
    },
    {
        "question_id": "voc_004",
        "text": (
            '"Despite his ________ manner, the professor was widely respected '
            'for his brilliant lectures." Which word best fills the blank?'
        ),
        "options": {"A": "pedantic", "B": "affable", "C": "cantankerous", "D": "eloquent"},
        "correct_answer": "C",
        "difficulty": 0.70,
        "topic": "Vocabulary",
        "tags": ["sentence completion", "GRE vocab"],
    },
    {
        "question_id": "voc_005",
        "text": 'The word "sanguine" most nearly means:',
        "options": {"A": "pessimistic", "B": "violent", "C": "optimistic", "D": "indecisive"},
        "correct_answer": "C",
        "difficulty": 0.80,
        "topic": "Vocabulary",
        "tags": ["GRE vocab", "high difficulty"],
    },
    # ── Reading Comprehension (5 questions) ──────────────────────────────────
    {
        "question_id": "rc_001",
        "text": (
            'Passage: "The printing press, invented in the 15th century, '
            "revolutionized the spread of information across Europe.\" "
            "What is the primary purpose of this sentence?"
        ),
        "options": {
            "A": "To compare the printing press to modern technology",
            "B": "To introduce a historical invention and its impact",
            "C": "To argue that Europe was technologically superior",
            "D": "To describe how a printing press works",
        },
        "correct_answer": "B",
        "difficulty": 0.25,
        "topic": "Reading Comprehension",
        "tags": ["main idea", "passage analysis"],
    },
    {
        "question_id": "rc_002",
        "text": (
            'Passage: "While proponents of renewable energy cite falling costs '
            "and environmental benefits, critics argue that intermittency and "
            'grid instability remain unresolved challenges." '
            "Which best describes the author's tone?"
        ),
        "options": {"A": "Strongly pro-renewable", "B": "Strongly critical", "C": "Balanced", "D": "Sarcastic"},
        "correct_answer": "C",
        "difficulty": 0.40,
        "topic": "Reading Comprehension",
        "tags": ["author's tone", "inference"],
    },
    {
        "question_id": "rc_003",
        "text": (
            'Passage: "The study found a strong correlation between sleep '
            "deprivation and reduced cognitive performance, though causality "
            'was not established." '
            "Which of the following conclusions is supported by the passage?"
        ),
        "options": {
            "A": "Lack of sleep causes cognitive decline",
            "B": "Cognitive performance improves with sleep",
            "C": "Sleep deprivation is associated with worse cognitive performance",
            "D": "The study proved that sleep deprivation is harmful",
        },
        "correct_answer": "C",
        "difficulty": 0.55,
        "topic": "Reading Comprehension",
        "tags": ["inference", "correlation vs causation"],
    },
    {
        "question_id": "rc_004",
        "text": (
            'Passage: "The philosopher argued that moral relativism, while '
            "intellectually appealing, ultimately undermines any basis for "
            'cross-cultural ethical judgments." '
            "The author's primary critique of moral relativism is that it:"
        ),
        "options": {
            "A": "Is too difficult to understand",
            "B": "Prevents universal ethical standards",
            "C": "Ignores cultural differences",
            "D": "Promotes cultural imperialism",
        },
        "correct_answer": "B",
        "difficulty": 0.75,
        "topic": "Reading Comprehension",
        "tags": ["critical reasoning", "philosophy"],
    },
    {
        "question_id": "rc_005",
        "text": (
            'Passage: "Though initially dismissed as pseudoscience, '
            "germ theory eventually supplanted miasma theory after Pasteur's "
            'landmark experiments." '
            "The word 'supplanted' in this context most nearly means:"
        ),
        "options": {"A": "supported", "B": "replaced", "C": "confirmed", "D": "complicated"},
        "correct_answer": "B",
        "difficulty": 0.35,
        "topic": "Reading Comprehension",
        "tags": ["vocabulary in context", "science history"],
    },
    # ── Data Analysis (5 questions) ──────────────────────────────────────────
    {
        "question_id": "da_001",
        "text": "What is the median of the set {3, 7, 1, 9, 5}?",
        "options": {"A": "3", "B": "5", "C": "7", "D": "9"},
        "correct_answer": "B",
        "difficulty": 0.20,
        "topic": "Data Analysis",
        "tags": ["median", "statistics", "descriptive stats"],
    },
    {
        "question_id": "da_002",
        "text": (
            "A data set has a mean of 50 and a standard deviation of 10. "
            "Approximately what percentage of values fall within one standard "
            "deviation of the mean (assuming normal distribution)?"
        ),
        "options": {"A": "50%", "B": "68%", "C": "95%", "D": "99%"},
        "correct_answer": "B",
        "difficulty": 0.45,
        "topic": "Data Analysis",
        "tags": ["normal distribution", "standard deviation"],
    },
    {
        "question_id": "da_003",
        "text": (
            "A bag contains 4 red and 6 blue marbles. "
            "If one marble is drawn at random, what is the probability it is red?"
        ),
        "options": {"A": "0.3", "B": "0.4", "C": "0.5", "D": "0.6"},
        "correct_answer": "B",
        "difficulty": 0.30,
        "topic": "Data Analysis",
        "tags": ["probability", "basic"],
    },
    {
        "question_id": "da_004",
        "text": (
            "In a dataset, the values are: 10, 20, 20, 30, 40. "
            "Which measure of central tendency is most affected by adding the outlier 200?"
        ),
        "options": {"A": "Mode", "B": "Median", "C": "Mean", "D": "Range"},
        "correct_answer": "C",
        "difficulty": 0.50,
        "topic": "Data Analysis",
        "tags": ["outliers", "mean vs median", "statistics"],
    },
    {
        "question_id": "da_005",
        "text": (
            "Two events A and B are independent. P(A) = 0.4 and P(B) = 0.5. "
            "What is P(A and B)?"
        ),
        "options": {"A": "0.1", "B": "0.2", "C": "0.45", "D": "0.9"},
        "correct_answer": "B",
        "difficulty": 0.65,
        "topic": "Data Analysis",
        "tags": ["probability", "independent events"],
    },
]


async def seed():
    client = AsyncIOMotorClient(settings.mongodb_uri)
    db = client[settings.database_name]

    # Drop and recreate for clean seeding
    await db.questions.drop()
    await db.questions.create_index("question_id", unique=True)
    await db.questions.create_index("difficulty")
    await db.questions.create_index("topic")

    await db.questions.insert_many(QUESTIONS)
    print(f"✅  Seeded {len(QUESTIONS)} questions into '{settings.database_name}.questions'")

    # Ensure user_sessions indexes
    await db.user_sessions.create_index("session_id", unique=True)
    print("✅  Created indexes on 'user_sessions'")

    client.close()


if __name__ == "__main__":
    asyncio.run(seed())
