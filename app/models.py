from sqlalchemy import Column, Integer, String, Text
from app.database import Base


class Post(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(160), nullable=False)
    content = Column(Text, nullable=False)
    author = Column(String(80), default="Admin")
    created_at = Column(String, nullable=False)
