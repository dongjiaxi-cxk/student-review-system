from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.wrong_question import WrongQuestion
from app.models.question import Question
from app.models.answer_record import AnswerRecord
from app.schemas.question import QuestionOut
from app.utils.auth import get_current_user
from app.models.user import User

router = APIRouter(prefix="/api/wrong-questions", tags=["错题"])


@router.get("/", response_model=List[dict])
def get_wrong_questions(
    course_id: int = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(WrongQuestion).filter(WrongQuestion.user_id == current_user.id)
    wrongs = q.all()

    result = []
    for w in wrongs:
        question = db.query(Question).filter(Question.id == w.question_id).first()
        if question and (course_id is None or question.course_id == course_id):
            result.append({
                "id": w.id,
                "question_id": w.question_id,
                "wrong_count": w.wrong_count,
                "question": QuestionOut.model_validate(question).model_dump(),
            })
    return result


@router.post("/retry/{question_id}")
def retry_wrong_question(
    question_id: int,
    user_answer: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    question = db.query(Question).filter(Question.id == question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="题目不存在")

    if question.type == "multi":
        is_correct = "".join(sorted(user_answer.upper())) == "".join(sorted(question.answer.upper()))
    else:
        is_correct = user_answer.strip().upper() == question.answer.strip().upper()

    # Save answer record
    record = AnswerRecord(
        user_id=current_user.id,
        question_id=question_id,
        user_answer=user_answer,
        is_correct=is_correct,
    )
    db.add(record)

    if is_correct:
        wrong = db.query(WrongQuestion).filter(
            WrongQuestion.user_id == current_user.id,
            WrongQuestion.question_id == question_id,
        ).first()
        if wrong:
            db.delete(wrong)

    db.commit()
    return {"is_correct": is_correct, "correct_answer": question.answer, "analysis": question.analysis}


@router.delete("/{question_id}")
def remove_wrong_question(
    question_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    wrong = db.query(WrongQuestion).filter(
        WrongQuestion.user_id == current_user.id,
        WrongQuestion.question_id == question_id,
    ).first()
    if not wrong:
        raise HTTPException(status_code=404, detail="错题不存在")
    db.delete(wrong)
    db.commit()
    return {"message": "移除成功"}
