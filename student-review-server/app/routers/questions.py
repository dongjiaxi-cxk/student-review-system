from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models.question import Question
from app.schemas.question import QuestionCreate, QuestionUpdate, QuestionOut, QuestionBatch
from app.utils.auth import get_current_user, require_admin
from app.models.user import User

router = APIRouter(prefix="/api/questions", tags=["题目"])


@router.get("/", response_model=List[QuestionOut])
def get_questions(
    course_id: Optional[int] = None,
    chapter: Optional[str] = None,
    type: Optional[str] = None,
    difficulty: Optional[int] = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    q = db.query(Question)
    if course_id:
        q = q.filter(Question.course_id == course_id)
    if chapter:
        q = q.filter(Question.chapter == chapter)
    if type:
        q = q.filter(Question.type == type)
    if difficulty:
        q = q.filter(Question.difficulty == difficulty)
    return q.order_by(Question.id).all()


@router.get("/chapters")
def get_chapters(
    course_id: int = Query(...),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    chapters = db.query(Question.chapter).filter(
        Question.course_id == course_id,
        Question.chapter.isnot(None),
    ).distinct().all()
    return [c[0] for c in chapters if c[0]]


@router.get("/practice", response_model=List[QuestionOut])
def get_practice_questions(
    course_id: int = Query(...),
    chapter: Optional[str] = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    q = db.query(Question).filter(Question.course_id == course_id)
    if chapter:
        q = q.filter(Question.chapter == chapter)
    questions = q.order_by(Question.id).all()
    # Don't return answers for practice mode
    result = []
    for question in questions:
        obj = QuestionOut.model_validate(question)
        obj.answer = None
        result.append(obj)
    return result


@router.get("/{question_id}", response_model=QuestionOut)
def get_question(question_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    question = db.query(Question).filter(Question.id == question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="题目不存在")
    return question


@router.post("/", response_model=QuestionOut)
def create_question(data: QuestionCreate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    question = Question(**data.model_dump())
    db.add(question)
    db.commit()
    db.refresh(question)
    return question


@router.put("/{question_id}", response_model=QuestionOut)
def update_question(
    question_id: int, data: QuestionUpdate, db: Session = Depends(get_db), _: User = Depends(require_admin)
):
    question = db.query(Question).filter(Question.id == question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="题目不存在")
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(question, key, value)
    db.commit()
    db.refresh(question)
    return question


@router.delete("/{question_id}")
def delete_question(question_id: int, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    question = db.query(Question).filter(Question.id == question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="题目不存在")
    db.delete(question)
    db.commit()
    return {"message": "删除成功"}


@router.post("/batch", response_model=List[QuestionOut])
def batch_create_questions(data: QuestionBatch, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    questions = []
    for q_data in data.questions:
        question = Question(**q_data.model_dump())
        db.add(question)
        questions.append(question)
    db.commit()
    for q in questions:
        db.refresh(q)
    return questions
