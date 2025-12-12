from fastapi import FastAPI, UploadFile, File, HTTPException
import httpx

from config import FILE_STORING_URL, FILE_ANALYSIS_URL

app = FastAPI(title="API Gateway")


@app.get("/")
def root():
    return {"message": "Gateway is alive"}


@app.post("/submit")
async def submit_homework(
    student_id: int,
    assignment_id: int,
    file: UploadFile = File(...),
):
    contents = await file.read()

    async with httpx.AsyncClient() as client:
        store_resp = await client.post(
            f"{FILE_STORING_URL}/internal/files",
            params={
                "student_id": student_id,
                "assignment_id": assignment_id,
            },
            files={"file": (file.filename, contents)},
            timeout=30.0,
        )

    if store_resp.status_code != 200:
        raise HTTPException(status_code=500, detail="file_storing service error")

    data = store_resp.json()
    file_id = data["file_id"]

    async with httpx.AsyncClient() as client:
        analysis_resp = await client.post(
            f"{FILE_ANALYSIS_URL}/internal/analyze/{file_id}",
            timeout=60.0,
        )

    if analysis_resp.status_code != 200:
        raise HTTPException(status_code=500, detail="file_analysis service error")

    return analysis_resp.json()


@app.get("/report/{file_id}")
async def get_report(file_id: int):
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            f"{FILE_ANALYSIS_URL}/internal/report/{file_id}",
            timeout=30.0,
        )

    if resp.status_code != 200:
        try:
            detail = resp.json().get("detail", "analysis service error")
        except Exception:
            detail = "analysis service error"
        raise HTTPException(status_code=resp.status_code, detail=detail)

    return resp.json()


@app.get("/works/{assignment_id}/reports")
async def get_reports_for_assignment(assignment_id: int):
    async with httpx.AsyncClient() as client:
        files_resp = await client.get(
            f"{FILE_STORING_URL}/internal/assignments/{assignment_id}/files",
            timeout=30.0,
        )
    if files_resp.status_code != 200:
        raise HTTPException(status_code=500, detail="Error fetching files")

    files = files_resp.json()
    reports = []

    for file in files:
        file_id = file["file_id"]
        async with httpx.AsyncClient() as client:
            report_resp = await client.get(
                f"{FILE_ANALYSIS_URL}/internal/report/{file_id}",
                timeout=30.0,
            )
        if report_resp.status_code == 200:
            reports.append(report_resp.json())
        else:
            reports.append({"file_id": file_id, "error": "analysis failed"})

    return reports
