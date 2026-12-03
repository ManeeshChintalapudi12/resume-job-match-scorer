"""Resume–Job Match Scorer API.

Paste a resume and a job description, get a 0–100 match score with the
matched skills, the missing skills, and section-by-section feedback.

Run locally:
    uvicorn app.main:app --reload
Then open http://127.0.0.1:8000 for the web UI, or POST to /score.
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse

from .models import HealthResponse, ScoreRequest, ScoreResponse, SkillsResponse
from .scorer import score_resume
from .taxonomy import all_skills, taxonomy_summary

app = FastAPI(
    title="Resume–Job Match Scorer",
    description=(
        "Scores how well a resume matches a job description: overall score, "
        "matched and missing skills, and per-section feedback. Runs fully "
        "locally — no API keys required."
    ),
    version="1.0.0",
)

_STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(_STATIC_DIR / "index.html")


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", skills_in_taxonomy=len(all_skills()))


@app.get("/skills", response_model=SkillsResponse)
def skills() -> SkillsResponse:
    categories = taxonomy_summary()
    return SkillsResponse(
        categories=categories,
        total_skills=sum(len(v) for v in categories.values()),
    )


@app.post("/score", response_model=ScoreResponse)
def score(request: ScoreRequest) -> ScoreResponse:
    result = score_resume(request.resume_text, request.job_description)
    return ScoreResponse(
        overall_score=result.overall_score,
        verdict=result.verdict,
        skill_score=result.skill_score,
        similarity_score=result.similarity_score,
        section_score=result.section_score,
        matched_skills=result.matched_skills,
        missing_skills=result.missing_skills,
        sections=[
            {"name": s.name, "present": s.present, "feedback": s.feedback}
            for s in result.sections
        ],
        tips=result.tips,
    )
