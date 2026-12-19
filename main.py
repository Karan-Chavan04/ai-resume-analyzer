import os
from dotenv import load_dotenv
from google import genai
from google.genai import types, errors
from fastapi import FastAPI, HTTPException, File, Form, UploadFile
from pydantic import BaseModel
from db import init_db,save_analysis,list_analysis,get_analysis
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import io
from pypdf import PdfReader



load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

app=FastAPI(title="AI Resume Analyzer API")

app.mount("/static", StaticFiles(directory="static"),name="static")

@app.get("/")
def read_index():
    return FileResponse("static/index.html")

init_db()

class ResumeRequest(BaseModel):
    resume_text: str
    target_role: str
    job_description: str | None = None

class BulletRewrite(BaseModel):
    original: str
    rewritten: str
    reason: str

class ResumeResponse(BaseModel):
    target_role: str
    fit_summary: str
    focus_areas: list[str]
    evidence_backed_strengths: list[str]
    unground_or_weak_areas: list[str]
    improved_bullets: list[BulletRewrite]



@app.post("/analyze",response_model=ResumeResponse)
def analyze(req: ResumeRequest):
    prompt = f"""
    You are an honest technical recruiter and AI engineer reviewing a resume.
    Evaluate the resume strictly for the target role: {req.target_role}
    Optional job description: {req.job_description or "Not Provided"}

    Strict rules:
    1. DO NOT invent any skills, tools, metrics, or experience that are not explicitly written in the resume.
    2. For evidence_backed_strengths, only list skills that are actually backed by a project or experience bullet in the resume.
    3. For ungrounded_or_weak_areas, flag any skills mentioned without proof OR important gaps compared to the target role/job description.
    4. For improved_bullets, rewrite weak bullet points using ONLY facts already present in the resume so they sound sharper and clearer for {req.target_role}. Explain why each rewrite is better in the reason field.
    5. For focus_areas, give 3 to 5 practical next steps or skills to strengthen for this role.

    Resume:
    {req.resume_text}
    """
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=ResumeResponse,
            ),
        )
    except errors.APIError as exc:
        status=exc.code if exc.code in (429, 503) else 502
        raise HTTPException(
            status_code=status,
            detail=f"Gemini API temporarily unavailable ({exc.code}). Please retry.",
        ) from exc


    result= ResumeResponse.model_validate_json(response.text)
    save_analysis(
        target_role=req.target_role, 
        resume_text=req.resume_text, 
        response_json=result.model_dump_json(),
        )
    return result

MAX_PDF_BYTES = 5 * 1024 * 1024

def extract_pdf_text(file_bytes: bytes) -> str:
    reader = PdfReader(io.BytesIO(file_bytes))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages).strip()

@app.post("/analyze-pdf", response_model=ResumeResponse)
async def analyze_pdf(
    target_role: str = Form(...),
    job_description: str | None = Form(default=None),
    file: UploadFile = File(...),
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a valid .pdf file.")

    content = await file.read()
    if len(content) > MAX_PDF_BYTES:
        raise HTTPException(status_code=400, detail="PDF file must be 5 MB or smaller.")

    try:
        resume_text = extract_pdf_text(content)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not read text from this PDF: {exc}") from exc

    if not resume_text:
        raise HTTPException(
            status_code=400,
            detail="No extractable text found in PDF. If it is a scanned image, paste the resume text instead.",
        )

    return analyze(
        ResumeRequest(
            resume_text=resume_text,
            target_role=target_role,
            job_description=job_description,
        )
    )


@app.get("/analyses")
def get_recent_analyses(limit: int=20):
    return list_analysis(limit=limit)

@app.get("/analyses/{analysis_id}")
def get_single_analysis(analysis_id: int):
    row = get_analysis(analysis_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Analysis Not Found")
    
    return {
        "id": row["id"],
        "target_role": row["target_role"],
        "created_at": row["created_at"],
        "analysis": ResumeResponse.model_validate_json(row["response_json"]),
    }