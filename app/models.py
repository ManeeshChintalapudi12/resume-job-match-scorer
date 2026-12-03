from typing import Dict, List

from pydantic import BaseModel, Field, field_validator

# Minimum lengths are checked *after* stripping (see the validators below),
# so a body full of whitespace fails validation instead of being scored.
MIN_RESUME_CHARS = 100
MIN_JD_CHARS = 50
MAX_TEXT_CHARS = 60_000


class ScoreRequest(BaseModel):
    resume_text: str = Field(..., min_length=MIN_RESUME_CHARS, max_length=MAX_TEXT_CHARS)
    job_description: str = Field(..., min_length=MIN_JD_CHARS, max_length=MAX_TEXT_CHARS)

    @field_validator("resume_text", "job_description", mode="before")
    @classmethod
    def _strip_text(cls, value):
        # Strip before the length constraints run, so text made only of
        # whitespace fails min_length with a clear 422 instead of
        # producing a meaningless score of zero.
        if isinstance(value, str):
            return value.strip()
        return value


class SkillHit(BaseModel):
    skill: str
    category: str


class SectionFeedback(BaseModel):
    name: str
    present: bool
    feedback: str


class ScoreResponse(BaseModel):
    overall_score: float = Field(..., ge=0, le=100)
    verdict: str
    skill_score: float
    similarity_score: float
    section_score: float
    matched_skills: List[SkillHit]
    missing_skills: List[SkillHit]
    sections: List[SectionFeedback]
    tips: List[str]


class HealthResponse(BaseModel):
    status: str
    skills_in_taxonomy: int


class SkillsResponse(BaseModel):
    categories: Dict[str, List[str]]
    total_skills: int
