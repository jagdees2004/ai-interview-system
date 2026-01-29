from app.ai.llm import get_llm_and_model

def evaluate_interview(questions, answers):
    client, model = get_llm_and_model()

    prompt = f"""
You are an interview evaluator.

Questions:
{questions}

Candidate Answers:
{answers}

Provide:
1. Overall score out of 10
2. Strengths
3. Weak areas
4. Ideal answer summary
5. Suggestions
"""

    response = client.models.generate_content(
        model=model,
        contents=prompt
    )

    return response.text
