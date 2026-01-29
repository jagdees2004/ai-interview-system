import uuid

_sessions = {}

def create_session(questions):
    session_id = str(uuid.uuid4())
    _sessions[session_id] = {
        "questions": questions,
        "answers": [],
        "current": 0
    }
    return session_id

def get_next_question(session_id):
    session = _sessions[session_id]
    idx = session["current"]

    if idx >= len(session["questions"]):
        return None

    return idx + 1, session["questions"][idx]

def save_answer(session_id, answer_text):
    _sessions[session_id]["answers"].append(answer_text)
    _sessions[session_id]["current"] += 1

def get_session_data(session_id):
    return _sessions[session_id]
