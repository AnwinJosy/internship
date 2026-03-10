"""
Adaptive Algorithm — 1-Dimension Item Response Theory (IRT)
===========================================================

We use the **1PL (Rasch) model**:

    P(correct | θ, b) = 1 / (1 + exp(-(θ - b)))

Where:
    θ  = student ability (latent trait, logit scale, typically in [-3, 3])
    b  = item difficulty (logit scale, mapped from [0.1, 1.0] → [-2.5, 2.5])

After each response we update θ using a simplified **Maximum Likelihood step**
(Newton–Raphson single iteration), which is the standard online IRT update:

    θ_new = θ_old + (r - P) / (P * (1 - P))

Where r = 1 if correct, 0 if incorrect, and P is the predicted probability.

We clamp θ to [-3, 3] to avoid divergence on streaks of all-correct / all-wrong.

Difficulty selection maps θ → [0.1, 1.0] so we can query MongoDB by difficulty.
"""

import math
from typing import Optional


MAX_QUESTIONS = 10
DIFFICULTY_WINDOW = 0.15       # ±window around target difficulty for question selection
MIN_DIFFICULTY = 0.1
MAX_DIFFICULTY = 1.0
MIN_THETA = -3.0
MAX_THETA = 3.0


def _difficulty_to_logit(d: float) -> float:
    """Map difficulty [0.1, 1.0] → logit [-2.5, 2.5]."""
    return (d - 0.1) / 0.9 * 5.0 - 2.5


def _theta_to_difficulty(theta: float) -> float:
    """Map theta [-3, 3] → difficulty [0.1, 1.0]."""
    normalized = (theta + 3.0) / 6.0       # [0, 1]
    return round(MIN_DIFFICULTY + normalized * (MAX_DIFFICULTY - MIN_DIFFICULTY), 3)


def irt_probability(theta: float, difficulty_logit: float) -> float:
    """1PL Rasch: P(correct | θ, b)."""
    return 1.0 / (1.0 + math.exp(-(theta - difficulty_logit)))


def update_ability(theta: float, difficulty: float, is_correct: bool) -> float:
    """
    Single Newton–Raphson step on the log-likelihood.

    Returns updated theta, clamped to [MIN_THETA, MAX_THETA].
    """
    b = _difficulty_to_logit(difficulty)
    p = irt_probability(theta, b)

    # Fisher information denominator: P*(1-P); add epsilon to avoid div/0
    info = p * (1.0 - p) + 1e-9

    response = 1.0 if is_correct else 0.0
    theta_new = theta + (response - p) / info

    return max(MIN_THETA, min(MAX_THETA, theta_new))


def select_target_difficulty(theta: float) -> tuple[float, float]:
    """
    Return (low, high) difficulty bounds for the next question.

    We target a difficulty slightly above current ability to keep the test
    informative — the point of maximum IRT information is where P ≈ 0.5,
    i.e. b ≈ θ, so we add a small upward bias (+0.1 difficulty units) to
    keep things challenging but not impossible.
    """
    target = _theta_to_difficulty(theta)
    target = min(MAX_DIFFICULTY, target + 0.05)   # slight upward bias

    low = max(MIN_DIFFICULTY, round(target - DIFFICULTY_WINDOW, 3))
    high = min(MAX_DIFFICULTY, round(target + DIFFICULTY_WINDOW, 3))
    return low, high


def is_test_complete(questions_answered: int) -> bool:
    return questions_answered >= MAX_QUESTIONS
