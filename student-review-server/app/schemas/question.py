from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class QuestionCreate(BaseModel):
    course_id: int
    type: str
    content: str
    option_a: Optional[str] = None
    option_b: Optional[str] = None
    option_c: Optional[str] = None
    option_d: Optional[str] = None
    answer: str
    analysis: Optional[str] = None
    difficulty: int = 1
    chapter: Optional[str] = None


class QuestionUpdate(BaseModel):
    course_id: Optional[int] = None
    type: Optional[str] = None
    content: Optional[str] = None
    option_a: Optional[str] = None
    option_b: Optional[str] = None
    option_c: Optional[str] = None
    option_d: Optional[str] = None
    answer: Optional[str] = None
    analysis: Optional[str] = None
    difficulty: Optional[int] = None
    chapter: Optional[str] = None


class QuestionOut(BaseModel):
    id: int
    course_id: int
    type: str
    content: str
    option_a: Optional[str] = None
    option_b: Optional[str] = None
    option_c: Optional[str] = None
    option_d: Optional[str] = None
    answer: Optional[str] = None
    analysis: Optional[str] = None
    difficulty: int = 1
    chapter: Optional[str] = None
    create_time: Optional[datetime] = None

    class Config:
        from_attributes = True


class QuestionBatch(BaseModel):
    questions: List[QuestionCreate]
