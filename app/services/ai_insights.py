import httpx
from collections import defaultdict
from app.core.config import settings

HF_URL = "https://router.huggingface.co/together/v1/chat/completions"


def _build_performance_summary(responses) -> str:
    topic_stats = defaultdict(lambda: {"correct": 0, "total": 0, "max_difficulty": 0.0})
    for r in responses:
        t = r.topic
        topic_stats[t]["total"] += 1
        if r.is_correct:
            topic_stats[t]["correct"] += 1
        topic_stats[t]["max_difficulty"] = max(topic_stats[t]["max_difficulty"], r.difficulty)

    lines = []
    for topic, stats in topic_stats.items():
        pct = round(stats["correct"] / stats["total"] * 100)
        lines.append(
            f"- {topic}: {stats['correct']}/{stats['total']} correct ({pct}%), "
            f"max difficulty = {stats['max_difficulty']:.2f}/1.0"
        )
    return "\n".join(lines)


async def generate_study_plan(ability_score: float, responses) -> str:
    if not settings.hf_api_key:
        return "HF_API_KEY not set."

    summary = _build_performance_summary(responses)
    correct = sum(1 for r in responses if r.is_correct)
    total = len(responses)

    prompt = f"""You are an expert GRE tutor. A student just completed an adaptive diagnostic test.

Student Performance:
- Ability score (theta): {ability_score:.3f} (scale -3 to +3, 0 is average)
- Accuracy: {correct}/{total} correct

Per-Topic Breakdown:
{summary}

Write a concise 3-step study plan tailored to this student's weaknesses.
Each step should: name the weakness, recommend a strategy, give a measurable practice goal.
Keep it under 250 words."""

    headers = {
        "Authorization": f"Bearer {settings.hf_api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "meta-llama/Meta-Llama-3.1-8B-Instruct-Turbo",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 400,
        "temperature": 0.7,
    }

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            res = await client.post(HF_URL, headers=headers, json=payload)
            print(f"HF status: {res.status_code}")
            print(f"HF response: {res.text[:300]}")

            if res.status_code == 200:
                data = res.json()
                return data["choices"][0]["message"]["content"]
            return f"Study plan unavailable (status {res.status_code}): {res.text[:200]}"
    except Exception as e:
        print(f"HF exception: {e}")
        return f"Study plan generation failed: {str(e)}"