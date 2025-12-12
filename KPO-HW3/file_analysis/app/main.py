import hashlib

import httpx
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session

from db import Base, engine, SessionLocal
from models import AnalysedFile

FILE_STORING_URL = "http://file_storing:8001"

Base.metadata.create_all(bind=engine)

app = FastAPI(title="File Analysis Service")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def hash_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


@app.post("/internal/analyze/{file_id}")
async def analyze(file_id: int, db: Session = Depends(get_db)):
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            f"{FILE_STORING_URL}/internal/files/{file_id}/content",
            timeout=30.0,
        )
    if resp.status_code != 200:
        raise HTTPException(status_code=500, detail="cannot get file content")

    file_bytes = resp.content
    h = hash_bytes(file_bytes)

    existing = (
        db.query(AnalysedFile)
        .filter(AnalysedFile.file_hash == h)
        .first()
    )

    if existing and existing.file_id != file_id:
        analysed = AnalysedFile(
            file_id=file_id,
            file_hash=h,
            is_plagiarism=True,
            original_file_id=existing.file_id,
        )
    else:
        analysed = AnalysedFile(
            file_id=file_id,
            file_hash=h,
            is_plagiarism=False,
            original_file_id=None,
        )

    db.add(analysed)
    db.commit()
    db.refresh(analysed)

    return {
        "file_id": analysed.file_id,
        "is_plagiarism": analysed.is_plagiarism,
        "original_file_id": analysed.original_file_id,
    }


@app.get("/internal/report/{file_id}")
def get_report(file_id: int, db: Session = Depends(get_db)):
    analysed = (
        db.query(AnalysedFile)
        .filter(AnalysedFile.file_id == file_id)
        .order_by(AnalysedFile.id.desc())
        .first()
    )
    if not analysed:
        raise HTTPException(status_code=404, detail="analysis not found")

    return {
        "file_id": analysed.file_id,
        "is_plagiarism": analysed.is_plagiarism,
        "original_file_id": analysed.original_file_id,
    }
