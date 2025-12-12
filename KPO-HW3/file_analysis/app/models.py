from sqlalchemy import Column, Integer, String, Boolean, DateTime, func
from db import Base

class AnalysedFile(Base):
    __tablename__ = "analysed_files"

    id = Column(Integer, primary_key=True, index=True)
    file_id = Column(Integer, index=True, nullable=False)
    file_hash = Column(String, index=True, nullable=False)
    is_plagiarism = Column(Boolean, default=False, nullable=False)
    original_file_id = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
