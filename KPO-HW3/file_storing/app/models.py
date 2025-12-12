from sqlalchemy import Column, Integer, String, DateTime, func
from db import Base


class StoredFile(Base):
    __tablename__ = "stored_files"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, index=True)
    assignment_id = Column(Integer, index=True)
    filename = Column(String, nullable=False)
    filepath = Column(String, unique=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
