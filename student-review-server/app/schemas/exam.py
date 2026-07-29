from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class ExamCreate(BaseModel):
    name: str
    course_id: Optional[int] = None
    duration: int = 60
    total_score: int = 100
    question_ids: List[int] = []


class ExamUpdate(BaseModel):
    name: Optional[str] = None
    course_id: Optional[int] = None
    duration: Optional[int] = None
    total_score: Optional[int] = None
    question_ids: Optional[List[int]] = None


class ExamOut(BaseModel):
    id: int
    name: str
    course_id: Optional[int] = None
    duration: int = 60
    total_score: int = 100
    create_time: Optional[datetime] = None
    question_count: int = 0

    class Config:
        from_attributes = True


class ExamAnswer(BaseModel):
    question_id: int
    user_answer: str


class ExamSubmit(BaseModel):
    answers: List[ExamAnswer]


class ExamRecordOut(BaseModel):
    id: int
    user_id: int
    exam_id: int
    score: int = 0
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None

    class Config:
        from_attributes = True
