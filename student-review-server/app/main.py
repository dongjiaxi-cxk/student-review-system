from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, Base, SessionLocal
from app.models import *  # noqa: ensure all models are imported
from app.routers import auth, courses, questions, answers, favorites, wrong_questions, exams, statistics, users
from app.utils.seed_data import seed_initial_data

app = FastAPI(title="学生期末复习做题系统", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080", "http://localhost:5173", "http://127.0.0.1:8080"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth.router)
app.include_router(courses.router)
app.include_router(questions.router)
app.include_router(answers.router)
app.include_router(favorites.router)
app.include_router(wrong_questions.router)
app.include_router(exams.router)
app.include_router(statistics.router)
app.include_router(users.router)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_initial_data(db)
    finally:
        db.close()


@app.get("/")
def root():
    return {"message": "学生期末复习做题系统 API", "version": "1.0.0"}
