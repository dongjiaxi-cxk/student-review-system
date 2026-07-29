from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.database import Base


class Exam(Base):
    __tablename__ = "exam"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False)
    course_id = Column(Integer, ForeignKey("course.id"), nullable=True)
    duration = Column(Integer, nullable=False, default=60)
    total_score = Column(Integer, default=100)
    create_time = Column(DateTime, server_default=func.now())


class ExamQuestion(Base):
    __tablename__ = "exam_question"

    id = Column(Integer, primary_key=True, autoincrement=True)
    exam_id = Column(Integer, ForeignKey("exam.id"), nullable=False)
    question_id = Column(Integer, ForeignKey("question.id"), nullable=False)
    score = Column(Integer, default=5)


class ExamRecord(Base):
    __tablename__ = "exam_record"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("user.id"), nullable=False)
    exam_id = Column(Integer, ForeignKey("exam.id"), nullable=False)
    score = Column(Integer, default=0)
    start_time = Column(DateTime, nullable=True)
    end_time = Column(DateTime, nullable=True)
