from app.ai.llm import get_llm_and_model

def generate_questions(field, experience, position):
    client, model = get_llm_and_model()

    prompt = f"""
Generate exactly 5 interview questions.

Field: {field}
Experience Level: {experience}
Position: {position}

Return only the questions, numbered.
"""

    response = client.models.generate_content(
        model=model,
        contents=prompt
    )

    questions = [q.strip() for q in response.text.split("\n") if q.strip()]
    return questions[:5]
