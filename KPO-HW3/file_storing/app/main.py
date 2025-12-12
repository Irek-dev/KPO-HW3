import os
import uuid

from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from db import Base, engine, SessionLocal
from models import StoredFile

Base.metadata.create_all(bind=engine)

STORAGE_DIR = os.path.join(os.path.dirname(__file__), "..", "storage")
STORAGE_DIR = os.path.abspath(STORAGE_DIR)
os.makedirs(STORAGE_DIR, exist_ok=True)

app = FastAPI(title="File Storing Service")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/internal/files")
async def save_file(
    student_id: int,
    assignment_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    # Читаем содержимое файла
    contents = await file.read()

    # Делаем уникальное имя
    _, ext = os.path.splitext(file.filename)
    unique_name = f"{uuid.uuid4()}{ext}"
    full_path = os.path.join(STORAGE_DIR, unique_name)

    # Пишем на диск
    try:
        with open(full_path, "wb") as f:
            f.write(contents)
    except OSError:
        raise HTTPException(status_code=500, detail="Failed to save file on disk")

    # Записываем в БД
    db_file = StoredFile(
        student_id=student_id,
        assignment_id=assignment_id,
        filename=file.filename,
        filepath=full_path,
    )
    db.add(db_file)
    db.commit()
    db.refresh(db_file)

    return {"file_id": db_file.id}


@app.get("/internal/files/{file_id}/content")
def get_file_content(file_id: int, db: Session = Depends(get_db)):
    db_file = db.query(StoredFile).filter(StoredFile.id == file_id).first()
    if not db_file:
        raise HTTPException(status_code=404, detail="File not found")

    try:
        with open(db_file.filepath, "rb") as f:
            data = f.read()
    except OSError:
        raise HTTPException(status_code=500, detail="File missing on disk")

    return Response(content=data, media_type="application/octet-stream")

@app.get("/internal/assignments/{assignment_id}/files")
def get_files_by_assignment(
    assignment_id: int, db: Session = Depends(get_db)
):
    files = db.query(StoredFile).filter(StoredFile.assignment_id == assignment_id).all()
    return [{"file_id": file.id, "student_id": file.student_id, "filename": file.filename} for file in files]
