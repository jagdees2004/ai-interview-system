from fastapi import APIRouter, UploadFile, File
from fastapi.responses import JSONResponse

from app.models.schemas import InterviewStartRequest
from app.ai.question_generator import generate_questions
from app.ai.evaluator import evaluate_interview

from app.services.interview_session import (
    create_session,
    get_next_question,
    save_answer,
    get_session_data
)
from app.services.video_handler import save_video
from app.services.speech_to_text import transcribe_video

from app.db import SessionLocal
from app.db_models import (
    InterviewSession,
    Question,
    Answer,
    Evaluation
)

router = APIRouter(prefix="/interview")


# -------------------------------------------------
# START INTERVIEW
# -------------------------------------------------
@router.post("/start")
def start_interview(data: InterviewStartRequest):
    try:
        # 1️⃣ Generate questions using LLM
        questions = generate_questions(
            data.field,
            data.experience,
            data.position
        )

        # 2️⃣ Create in-memory session
        session_id = create_session(questions)

        # 3️⃣ SAVE SESSION + QUESTIONS TO SUPABASE
        db = SessionLocal()

        db.add(InterviewSession(
            id=session_id,
            field=data.field,
            experience=data.experience,
            position=data.position
        ))

        for i, q in enumerate(questions, start=1):
            db.add(Question(
                session_id=session_id,
                question_no=i,
                question_text=q
            ))

        db.commit()
        db.close()

        # 4️⃣ Send first question
        q_no, question = get_next_question(session_id)

        return {
            "session_id": session_id,
            "question_number": q_no,
            "question": question
        }

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "error": "Failed to start interview",
                "details": str(e)
            }
        )


# -------------------------------------------------
# SUBMIT ANSWER (VIDEO)
# -------------------------------------------------
@router.post("/answer/{session_id}")
def submit_answer(
    session_id: str,
    video: UploadFile = File(...)
):
    try:
        # 1️⃣ Get current session
        session = get_session_data(session_id)
        q_no = session["current"] + 1

        # 2️⃣ Save video file
        video_path = save_video(video, session_id, q_no)

        # 3️⃣ Speech-to-text (Whisper)
        try:
            transcript = transcribe_video(video_path)
        except Exception as e:
            return JSONResponse(
                status_code=500,
                content={
                    "error": "Speech-to-text failed",
                    "details": str(e)
                }
            )

        # 4️⃣ Save answer in memory
        save_answer(session_id, transcript)

        # 5️⃣ SAVE ANSWER TO SUPABASE
        db = SessionLocal()
        db.add(Answer(
            session_id=session_id,
            question_no=q_no,
            transcript=transcript,
            video_path=video_path
        ))
        db.commit()
        db.close()

        # 6️⃣ Check if more questions exist
        next_q = get_next_question(session_id)

        # -------------------------------------------------
        # FINAL EVALUATION
        # -------------------------------------------------
        if next_q is None:
            data = get_session_data(session_id)

            evaluation = evaluate_interview(
                data["questions"],
                data["answers"]
            )

            # 7️⃣ SAVE EVALUATION TO SUPABASE
            db = SessionLocal()
            db.add(Evaluation(
                session_id=session_id,
                evaluation_text=evaluation,
                overall_score=None
            ))
            db.commit()
            db.close()

            return {
                "message": "Interview completed",
                "evaluation": evaluation
            }

        # -------------------------------------------------
        # NEXT QUESTION
        # -------------------------------------------------
        q_no, question = next_q
        return {
            "question_number": q_no,
            "question": question
        }

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "error": "Failed to submit answer",
                "details": str(e)
            }
        )
