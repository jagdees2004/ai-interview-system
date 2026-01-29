from google import genai
from app.config import settings

_client = None
_model_name = None

def get_llm_and_model():
    global _client, _model_name

    if _client and _model_name:
        return _client, _model_name

    _client = genai.Client(api_key=settings.GEMINI_API_KEY)

    # List models and pick the first Gemini text model
    models = _client.models.list()

    for m in models:
        # Gemini text models always contain "gemini" in name
        if "gemini" in m.name.lower():
            _model_name = m.name
            break

    if not _model_name:
        raise RuntimeError("No Gemini model available for this API key")

    print(f"✅ Using Gemini model: {_model_name}")
    return _client, _model_name
