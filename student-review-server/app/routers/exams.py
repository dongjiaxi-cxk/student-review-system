from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from datetime import datetime

from app.database import get_db
from app.models.exam import Exam, ExamQuestion, ExamRecord
from app.models.question import Question
from app.models.wrong_question import WrongQuestion
from app.models.answer_record import AnswerRecord
from app.schemas.exam import ExamCreate, ExamUpdate, ExamOut, ExamSubmit, ExamRecordOut
from app.schemas.question import QuestionOut
from app.utils.auth import get_current_user, require_admin
from app.models.user import User

router = APIRouter(prefix="/api/exams", tags=["考试"])


@router.get("/", response_model=List[ExamOut])
def get_exams(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    exams = db.query(Exam).order_by(Exam.id.desc()).all()
    result = []
    for exam in exams:
        count = db.query(func.count(ExamQuestion.id)).filter(ExamQuestion.exam_id == exam.id).scalar()
        obj = ExamOut.model_validate(exam)
        obj.question_count = count
        result.append(obj)
    return result


@router.get("/records", response_model=List[ExamRecordOut])
def get_exam_records(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(ExamRecord).filter(ExamRecord.user_id == current_user.id).order_by(ExamRecord.id.desc()).all()


@router.get("/{exam_id}")
def get_exam_detail(
    exam_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="考试不存在")
    exam_questions = db.query(ExamQuestion).filter(ExamQuestion.exam_id == exam_id).all()
    question_ids = [eq.question_id for eq in exam_questions]
    questions = db.query(Question).filter(Question.id.in_(question_ids)).all() if question_ids else []
    # Return questions without answers
    q_list = []
    for q in questions:
        obj = QuestionOut.model_validate(q)
        obj.answer = None
        q_list.append(obj.model_dump())
    count = len(q_list)
    return {
        "id": exam.id,
        "name": exam.name,
        "course_id": exam.course_id,
        "duration": exam.duration,
        "total_score": exam.total_score,
        "question_count": count,
        "questions": q_list,
    }


@router.post("/", response_model=ExamOut)
def create_exam(data: ExamCreate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    exam = Exam(name=data.name, course_id=data.course_id, duration=data.duration, total_score=data.total_score)
    db.add(exam)
    db.flush()
    score_per_q = data.total_score // max(len(data.question_ids), 1)
    for qid in data.question_ids:
        eq = ExamQuestion(exam_id=exam.id, question_id=qid, score=score_per_q)
        db.add(eq)
    db.commit()
    db.refresh(exam)
    obj = ExamOut.model_validate(exam)
    obj.question_count = len(data.question_ids)
    return obj


@router.put("/{exam_id}", response_model=ExamOut)
def update_exam(
    exam_id: int, data: ExamUpdate, db: Session = Depends(get_db), _: User = Depends(require_admin)
):
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="考试不存在")
    if data.name is not None:
        exam.name = data.name
    if data.course_id is not None:
        exam.course_id = data.course_id
    if data.duration is not None:
        exam.duration = data.duration
    if data.total_score is not None:
        exam.total_score = data.total_score
    if data.question_ids is not None:
        db.query(ExamQuestion).filter(ExamQuestion.exam_id == exam_id).delete()
        score_per_q = exam.total_score // max(len(data.question_ids), 1)
        for qid in data.question_ids:
            eq = ExamQuestion(exam_id=exam_id, question_id=qid, score=score_per_q)
            db.add(eq)
    db.commit()
    db.refresh(exam)
    count = db.query(func.count(ExamQuestion.id)).filter(ExamQuestion.exam_id == exam_id).scalar()
    obj = ExamOut.model_validate(exam)
    obj.question_count = count
    return obj


@router.delete("/{exam_id}")
def delete_exam(exam_id: int, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="考试不存在")
    db.query(ExamQuestion).filter(ExamQuestion.exam_id == exam_id).delete()
    db.query(ExamRecord).filter(ExamRecord.exam_id == exam_id).delete()
    db.delete(exam)
    db.commit()
    return {"message": "删除成功"}


@router.post("/{exam_id}/start")
def start_exam(
    exam_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="考试不存在")

    record = ExamRecord(
        user_id=current_user.id,
        exam_id=exam_id,
        score=0,
        start_time=datetime.utcnow(),
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    exam_questions = db.query(ExamQuestion).filter(ExamQuestion.exam_id == exam_id).all()
    question_ids = [eq.question_id for eq in exam_questions]
    questions = db.query(Question).filter(Question.id.in_(question_ids)).all() if question_ids else []
    q_list = []
    for q in questions:
        obj = QuestionOut.model_validate(q)
        obj.answer = None
        q_list.append(obj.model_dump())

    return {
        "record_id": record.id,
        "exam_id": exam.id,
        "name": exam.name,
        "duration": exam.duration,
        "total_score": exam.total_score,
        "questions": q_list,
    }


@router.post("/{exam_id}/submit")
def submit_exam(
    exam_id: int,
    data: ExamSubmit,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="考试不存在")

    record = db.query(ExamRecord).filter(
        ExamRecord.exam_id == exam_id,
        ExamRecord.user_id == current_user.id,
        ExamRecord.end_time.is_(None),
    ).order_by(ExamRecord.id.desc()).first()

    if not record:
        raise HTTPException(status_code=400, detail="没有进行中的考试")

    exam_questions = db.query(ExamQuestion).filter(ExamQuestion.exam_id == exam_id).all()
    eq_map = {eq.question_id: eq for eq in exam_questions}

    total_score = 0
    details = []

    for ans in data.answers:
        question = db.query(Question).filter(Question.id == ans.question_id).first()
        if not question or ans.question_id not in eq_map:
            continue

        if question.type == "multi":
            is_correct = "".join(sorted(ans.user_answer.upper())) == "".join(sorted(question.answer.upper()))
        else:
            is_correct = ans.user_answer.strip().upper() == question.answer.strip().upper()

        if is_correct:
            total_score += eq_map[ans.question_id].score

        # Save answer record
        ar = AnswerRecord(
            user_id=current_user.id,
            question_id=ans.question_id,
            user_answer=ans.user_answer,
            is_correct=is_correct,
        )
        db.add(ar)

        # Handle wrong questions
        if not is_correct:
            wrong = db.query(WrongQuestion).filter(
                WrongQuestion.user_id == current_user.id,
                WrongQuestion.question_id == ans.question_id,
            ).first()
            if wrong:
                wrong.wrong_count += 1
            else:
                wrong = WrongQuestion(user_id=current_user.id, question_id=ans.question_id)
                db.add(wrong)

        details.append({
            "question_id": ans.question_id,
            "user_answer": ans.user_answer,
            "correct_answer": question.answer,
            "is_correct": is_correct,
        })

    record.score = total_score
    record.end_time = datetime.utcnow()
    db.commit()

    return {
        "record_id": record.id,
        "score": total_score,
        "total_score": exam.total_score,
        "details": details,
    }
