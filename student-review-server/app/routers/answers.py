from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models.answer_record import AnswerRecord
from app.models.question import Question
from app.models.wrong_question import WrongQuestion
from app.schemas.answer import AnswerSubmit, AnswerResult, AnswerRecordOut
from app.utils.auth import get_current_user
from app.models.user import User

router = APIRouter(prefix="/api/answers", tags=["答题"])


@router.post("/submit", response_model=AnswerResult)
def submit_answer(
    data: AnswerSubmit,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    question = db.query(Question).filter(Question.id == data.question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="题目不存在")

    # Compare answers
    if question.type == "multi":
        is_correct = "".join(sorted(data.user_answer.upper())) == "".join(sorted(question.answer.upper()))
    else:
        is_correct = data.user_answer.strip().upper() == question.answer.strip().upper()

    # Save answer record
    record = AnswerRecord(
        user_id=current_user.id,
        question_id=data.question_id,
        user_answer=data.user_answer,
        is_correct=is_correct,
    )
    db.add(record)

    # Handle wrong question
    if not is_correct:
        wrong = db.query(WrongQuestion).filter(
            WrongQuestion.user_id == current_user.id,
            WrongQuestion.question_id == data.question_id,
        ).first()
        if wrong:
            wrong.wrong_count += 1
        else:
            wrong = WrongQuestion(user_id=current_user.id, question_id=data.question_id, wrong_count=1)
            db.add(wrong)

    db.commit()
    return AnswerResult(is_correct=is_correct, correct_answer=question.answer, analysis=question.analysis)


@router.get("/records", response_model=List[AnswerRecordOut])
def get_records(
    course_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(AnswerRecord).filter(AnswerRecord.user_id == current_user.id)
    if course_id:
        q = q.join(Question).filter(Question.course_id == course_id)
    return q.order_by(AnswerRecord.create_time.desc()).limit(100).all()
