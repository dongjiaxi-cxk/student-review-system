from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class AnswerSubmit(BaseModel):
    question_id: int
    user_answer: str


class AnswerResult(BaseModel):
    is_correct: bool
    correct_answer: str
    analysis: Optional[str] = None


class AnswerRecordOut(BaseModel):
    id: int
    user_id: int
    question_id: int
    user_answer: Optional[str] = None
    is_correct: bool = False
    create_time: Optional[datetime] = None

    class Config:
        from_attributes = True
