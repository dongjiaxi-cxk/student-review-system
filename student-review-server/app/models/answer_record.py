from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.database import Base


class AnswerRecord(Base):
    __tablename__ = "answer_record"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("user.id"), nullable=False)
    question_id = Column(Integer, ForeignKey("question.id"), nullable=False)
    user_answer = Column(String(500), nullable=True)
    is_correct = Column(Boolean, default=False)
    create_time = Column(DateTime, server_default=func.now())
