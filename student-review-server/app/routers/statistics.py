from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta

from app.database import get_db
from app.models.user import User
from app.models.question import Question
from app.models.course import Course
from app.models.answer_record import AnswerRecord
from app.models.exam import Exam, ExamRecord
from app.utils.auth import get_current_user, require_admin

router = APIRouter(prefix="/api/statistics", tags=["统计"])


@router.get("/dashboard")
def student_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    total_answered = db.query(func.count(AnswerRecord.id)).filter(
        AnswerRecord.user_id == current_user.id
    ).scalar() or 0

    correct_count = db.query(func.count(AnswerRecord.id)).filter(
        AnswerRecord.user_id == current_user.id,
        AnswerRecord.is_correct == True,
    ).scalar() or 0

    accuracy = round(correct_count / total_answered * 100, 1) if total_answered > 0 else 0

    course_count = db.query(func.count(Course.id)).scalar() or 0

    exam_count = db.query(func.count(ExamRecord.id)).filter(
        ExamRecord.user_id == current_user.id
    ).scalar() or 0

    # Recent records
    recent = db.query(AnswerRecord).filter(
        AnswerRecord.user_id == current_user.id
    ).order_by(AnswerRecord.create_time.desc()).limit(10).all()

    recent_list = [
        {
            "question_id": r.question_id,
            "is_correct": r.is_correct,
            "create_time": r.create_time.isoformat() if r.create_time else None,
        }
        for r in recent
    ]

    return {
        "total_answered": total_answered,
        "correct_count": correct_count,
        "accuracy": accuracy,
        "course_count": course_count,
        "exam_count": exam_count,
        "recent_records": recent_list,
    }


@router.get("/learning-trend")
def learning_trend(
    days: int = 7,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = []
    for i in range(days - 1, -1, -1):
        day = datetime.utcnow().date() - timedelta(days=i)
        next_day = day + timedelta(days=1)

        total = db.query(func.count(AnswerRecord.id)).filter(
            AnswerRecord.user_id == current_user.id,
            AnswerRecord.create_time >= datetime.combine(day, datetime.min.time()),
            AnswerRecord.create_time < datetime.combine(next_day, datetime.min.time()),
        ).scalar() or 0

        correct = db.query(func.count(AnswerRecord.id)).filter(
            AnswerRecord.user_id == current_user.id,
            AnswerRecord.is_correct == True,
            AnswerRecord.create_time >= datetime.combine(day, datetime.min.time()),
            AnswerRecord.create_time < datetime.combine(next_day, datetime.min.time()),
        ).scalar() or 0

        accuracy = round(correct / total * 100, 1) if total > 0 else 0

        result.append({
            "date": day.isoformat(),
            "total": total,
            "correct": correct,
            "accuracy": accuracy,
        })
    return result


@router.get("/admin")
def admin_statistics(
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    user_count = db.query(func.count(User.id)).filter(User.role == "student").scalar() or 0
    question_count = db.query(func.count(Question.id)).scalar() or 0
    course_count = db.query(func.count(Course.id)).scalar() or 0
    exam_count = db.query(func.count(Exam.id)).scalar() or 0
    exam_record_count = db.query(func.count(ExamRecord.id)).scalar() or 0
    answer_count = db.query(func.count(AnswerRecord.id)).scalar() or 0

    correct_count = db.query(func.count(AnswerRecord.id)).filter(
        AnswerRecord.is_correct == True
    ).scalar() or 0
    overall_accuracy = round(correct_count / answer_count * 100, 1) if answer_count > 0 else 0

    # Popular questions (most answered)
    popular = db.query(
        AnswerRecord.question_id,
        func.count(AnswerRecord.id).label("count"),
    ).group_by(AnswerRecord.question_id).order_by(func.count(AnswerRecord.id).desc()).limit(5).all()

    popular_list = [{"question_id": p[0], "answer_count": p[1]} for p in popular]

    return {
        "user_count": user_count,
        "question_count": question_count,
        "course_count": course_count,
        "exam_count": exam_count,
        "exam_record_count": exam_record_count,
        "answer_count": answer_count,
        "overall_accuracy": overall_accuracy,
        "popular_questions": popular_list,
    }
