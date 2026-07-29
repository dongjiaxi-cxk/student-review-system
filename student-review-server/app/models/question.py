from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.database import Base


class Question(Base):
    __tablename__ = "question"

    id = Column(Integer, primary_key=True, autoincrement=True)
    course_id = Column(Integer, ForeignKey("course.id"), nullable=False)
    type = Column(String(20), nullable=False)  # single / multi / judge
    content = Column(Text, nullable=False)
    option_a = Column(String(500), nullable=True)
    option_b = Column(String(500), nullable=True)
    option_c = Column(String(500), nullable=True)
    option_d = Column(String(500), nullable=True)
    answer = Column(String(500), nullable=False)
    analysis = Column(Text, nullable=True)
    difficulty = Column(Integer, default=1)  # 1-5
    chapter = Column(String(100), nullable=True)
    create_time = Column(DateTime, server_default=func.now())
