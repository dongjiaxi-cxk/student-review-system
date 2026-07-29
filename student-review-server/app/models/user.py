from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from app.database import Base


class User(Base):
    __tablename__ = "user"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="student")
    email = Column(String(100), nullable=True)
    status = Column(Integer, default=1)  # 1=active, 0=disabled
    create_time = Column(DateTime, server_default=func.now())
