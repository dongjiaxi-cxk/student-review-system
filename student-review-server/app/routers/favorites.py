from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.favorite import FavoriteQuestion
from app.models.question import Question
from app.schemas.question import QuestionOut
from app.utils.auth import get_current_user
from app.models.user import User

router = APIRouter(prefix="/api/favorites", tags=["收藏"])


@router.get("/", response_model=List[QuestionOut])
def get_favorites(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    favs = db.query(FavoriteQuestion).filter(FavoriteQuestion.user_id == current_user.id).all()
    question_ids = [f.question_id for f in favs]
    if not question_ids:
        return []
    return db.query(Question).filter(Question.id.in_(question_ids)).all()


@router.post("/{question_id}")
def add_favorite(
    question_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    question = db.query(Question).filter(Question.id == question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="题目不存在")

    existing = db.query(FavoriteQuestion).filter(
        FavoriteQuestion.user_id == current_user.id,
        FavoriteQuestion.question_id == question_id,
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="已收藏该题目")

    fav = FavoriteQuestion(user_id=current_user.id, question_id=question_id)
    db.add(fav)
    db.commit()
    return {"message": "收藏成功"}


@router.delete("/{question_id}")
def remove_favorite(
    question_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    fav = db.query(FavoriteQuestion).filter(
        FavoriteQuestion.user_id == current_user.id,
        FavoriteQuestion.question_id == question_id,
    ).first()
    if not fav:
        raise HTTPException(status_code=404, detail="未收藏该题目")
    db.delete(fav)
    db.commit()
    return {"message": "取消收藏成功"}


@router.get("/check/{question_id}")
def check_favorite(
    question_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    fav = db.query(FavoriteQuestion).filter(
        FavoriteQuestion.user_id == current_user.id,
        FavoriteQuestion.question_id == question_id,
    ).first()
    return {"is_favorite": fav is not None}
