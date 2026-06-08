import json

from openai import OpenAI

from app.core.config import settings


def _get_client() -> OpenAI | None:
    if not settings.OPENAI_API_KEY:
        return None
    return OpenAI(api_key=settings.OPENAI_API_KEY)


def check_theory_answers(
    theory_questions: list[dict],
    student_text: str,
) -> list[dict]:
    if not theory_questions:
        return []

    client = _get_client()
    if not client:
        return _fallback_theory_check(theory_questions, student_text)

    prompt = f"""You are an exam checker. Compare the student's answers with model answers.

Student paper text:
{student_text}

Questions to evaluate (JSON):
{json.dumps(theory_questions, indent=2)}

Return ONLY valid JSON array with this structure for each question:
[
  {{
    "question_no": 1,
    "student_answer": "extracted answer from student text",
    "marks_awarded": 0-10,
    "max_marks": 10,
    "ai_feedback": "brief feedback"
  }}
]
Award marks fairly based on content match. Be lenient with wording differences if meaning is correct."""

    try:
        response = client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "You are a fair exam evaluator. Return only JSON."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )
        content = response.choices[0].message.content or "[]"
        content = content.strip()
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
        return json.loads(content)
    except Exception:
        return _fallback_theory_check(theory_questions, student_text)


def generate_overall_feedback(
    mcq_score: float,
    theory_score: float,
    total_marks: float,
    theory_results: list[dict],
) -> str:
    client = _get_client()
    if not client:
        pct = ((mcq_score + theory_score) / total_marks * 100) if total_marks else 0
        return f"Scored {mcq_score + theory_score:.1f}/{total_marks}. Performance: {pct:.0f}%."

    summary = json.dumps(
        {
            "mcq_score": mcq_score,
            "theory_score": theory_score,
            "total_marks": total_marks,
            "theory_feedback": [r.get("ai_feedback", "") for r in theory_results],
        },
        indent=2,
    )

    try:
        response = client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "Give brief encouraging exam feedback in 2-3 sentences.",
                },
                {"role": "user", "content": summary},
            ],
            temperature=0.5,
        )
        return response.choices[0].message.content or "Exam checked successfully."
    except Exception:
        return "Exam checked successfully. Review individual question feedback."


def _fallback_theory_check(
    theory_questions: list[dict],
    student_text: str,
) -> list[dict]:
    results = []
    student_lower = student_text.lower()
    for q in theory_questions:
        model = q.get("model_answer", "").lower()
        max_marks = q.get("marks", 10)
        overlap = sum(1 for word in model.split() if word in student_lower)
        ratio = overlap / max(len(model.split()), 1)
        awarded = round(max_marks * min(ratio * 1.5, 1.0), 1)
        results.append(
            {
                "question_no": q.get("question_no", 0),
                "student_answer": "(extracted from submission)",
                "marks_awarded": awarded,
                "max_marks": max_marks,
                "ai_feedback": "Keyword-based check (OpenAI not configured).",
            }
        )
    return results
