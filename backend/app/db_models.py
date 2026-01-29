from sqlalchemy import Column, String, Integer, Text, DateTime, Float
from datetime import datetime
from app.db import Base


class InterviewSession(Base):
    __tablename__ = "interview_sessions"

    id = Column(String, primary_key=True, index=True)
    field = Column(String)
    experience = Column(String)
    position = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String)
    question_no = Column(Integer)
    question_text = Column(Text)


class Answer(Base):
    __tablename__ = "answers"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String)
    question_no = Column(Integer)
    transcript = Column(Text)
    video_path = Column(String)


class Evaluation(Base):
    __tablename__ = "evaluations"

    session_id = Column(String, primary_key=True)
    evaluation_text = Column(Text)
    overall_score = Column(Float)
