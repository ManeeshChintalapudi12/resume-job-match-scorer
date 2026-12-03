"""Scoring engine: skill coverage, TF-IDF similarity, and section checks.

The score blends three transparent components so a user can see *why*
they got the number they got:

- Skill coverage (60%): share of the job description's taxonomy skills
  that also appear in the resume.
- Text similarity (25%): TF-IDF cosine similarity between the two texts.
- Section completeness (15%): share of the core resume sections present
  (summary, experience, skills, education).

No external APIs or models are required; everything runs locally with
the Python standard library.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, field
from typing import Dict, List, Set, Tuple

from .taxonomy import all_skills

# ---------------------------------------------------------------------------
# Text normalisation and skill extraction
# ---------------------------------------------------------------------------

def normalize_text(text: str) -> str:
    """Lowercase and unify common spellings so alias matching is reliable."""
    lowered = text.lower()
    lowered = lowered.replace("c sharp", "c#")
    lowered = lowered.replace("c-plus-plus", "c++")
    return lowered


def _alias_pattern(alias: str) -> re.Pattern:
    # Boundary-aware: the alias must not be glued to other word characters
    # (letters, digits, +, #, .) on either side. This stops "sql" matching
    # inside "mysql" while still matching "sql," or "(sql)".
    return re.compile(
        r"(?<![a-z0-9+#.])" + re.escape(alias) + r"(?![a-z0-9+#])"
    )


_ALIAS_PATTERNS: List[Tuple[str, str, re.Pattern]] = [
    (canonical, category, _alias_pattern(alias))
    for canonical, category, aliases in all_skills()
    for alias in aliases
]


def extract_skills(text: str) -> Dict[str, str]:
    """Return {canonical skill: category} for every taxonomy skill found."""
    normalized = normalize_text(text)
    found: Dict[str, str] = {}
    for canonical, category, pattern in _ALIAS_PATTERNS:
        if canonical not in found and pattern.search(normalized):
            found[canonical] = category
    return found


# ---------------------------------------------------------------------------
# TF-IDF cosine similarity (standard library only)
# ---------------------------------------------------------------------------

_TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9+#.]*[a-z0-9+#]|[a-z0-9]")

_STOPWORDS = {
    "a", "an", "the", "and", "or", "of", "to", "in", "on", "for", "with",
    "is", "are", "be", "will", "you", "your", "we", "our", "as", "at", "by",
    "this", "that", "it", "its", "from", "an", "including", "include",
    "work", "working", "experience", "years", "year", "team", "role", "job",
}


def _tokens(text: str) -> List[str]:
    tokens = _TOKEN_RE.findall(normalize_text(text))
    return [t for t in tokens if len(t) >= 2 and t not in _STOPWORDS]


def tfidf_cosine(text_a: str, text_b: str) -> float:
    """TF-IDF cosine similarity between two documents, in [0, 1]."""
    tokens_a, tokens_b = _tokens(text_a), _tokens(text_b)
    if not tokens_a or not tokens_b:
        return 0.0

    counts_a, counts_b = Counter(tokens_a), Counter(tokens_b)
    vocab = set(counts_a) | set(counts_b)
    n_docs = 2

    def vector(counts: Counter, total: int) -> Dict[str, float]:
        vec: Dict[str, float] = {}
        for term in vocab:
            if term not in counts:
                continue
            df = (1 if term in counts_a else 0) + (1 if term in counts_b else 0)
            idf = math.log((1 + n_docs) / (1 + df)) + 1.0
            vec[term] = (counts[term] / total) * idf
        return vec

    vec_a = vector(counts_a, len(tokens_a))
    vec_b = vector(counts_b, len(tokens_b))

    dot = sum(vec_a[t] * vec_b.get(t, 0.0) for t in vec_a)
    norm_a = math.sqrt(sum(v * v for v in vec_a.values()))
    norm_b = math.sqrt(sum(v * v for v in vec_b.values()))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)


# ---------------------------------------------------------------------------
# Resume section detection and feedback
# ---------------------------------------------------------------------------

_SECTION_HEADERS: Dict[str, List[str]] = {
    "Summary": ["summary", "professional summary", "profile", "objective", "about me"],
    "Experience": ["experience", "work experience", "professional experience", "employment history"],
    "Skills": ["skills", "technical skills", "core competencies", "technologies", "tech stack"],
    "Education": ["education", "academic background", "academic qualifications"],
    "Projects": ["projects", "personal projects", "selected projects", "portfolio"],
    "Certifications": ["certifications", "certificates", "licenses", "certifications & awards"],
}

# Sections that make up the completeness component of the score.
_CORE_SECTIONS = ["Summary", "Experience", "Skills", "Education"]

_METRIC_RE = re.compile(
    r"(\d+\s?%|\$\s?\d|\d[\d,]*\+?\s?(users|customers|requests|records|messages|transactions|downloads|clients|endpoints|services|tests))"
)


@dataclass
class SectionResult:
    name: str
    present: bool
    feedback: str


def detect_sections(resume_text: str) -> Dict[str, bool]:
    normalized = normalize_text(resume_text)
    present: Dict[str, bool] = {}
    for section, headers in _SECTION_HEADERS.items():
        present[section] = any(
            re.search(r"(?<![a-z])" + re.escape(header) + r"(?![a-z])", normalized)
            for header in headers
        )
    return present


def _section_feedback(
    name: str,
    present: bool,
    resume_text: str,
    missing_skills: List[str],
) -> str:
    if name == "Summary":
        if present:
            return "Summary section found — make sure it names the role you are targeting and your strongest matching skills."
        return "No summary section detected. Add 2–3 lines at the top naming the target role and your most relevant skills."
    if name == "Experience":
        if not present:
            return "No experience section detected. Recruiters and ATS parsers look for a clearly labelled Experience section."
        if _METRIC_RE.search(resume_text):
            return "Experience section found and it includes quantified results — good, that is what hiring managers scan for."
        return "Experience section found, but no quantified results were detected. Add numbers (%, throughput, users, time saved) to your bullets."
    if name == "Skills":
        if not present:
            return "No skills section detected. Add a dedicated Technical Skills section — it is the easiest place for ATS keyword matching."
        if missing_skills:
            return (
                "Skills section found. Consider adding the missing job skills listed above "
                "if you genuinely have them — never add skills you cannot discuss in an interview."
            )
        return "Skills section found and it covers the skills this job asks for."
    if name == "Education":
        if present:
            return "Education section found."
        return "No education section detected. Add your degree(s) — many ATS filters screen on education."
    if name == "Projects":
        if present:
            return "Projects section found — link each project to a live repo or demo where you can."
        return "No projects section detected. For engineering roles, 2–3 projects with links noticeably strengthen a resume."
    if name == "Certifications":
        if present:
            return "Certifications section found."
        return "No certifications section detected. If you hold any (cloud, AI, etc.), list them — they are cheap credibility."
    return ""


# ---------------------------------------------------------------------------
# Overall scoring
# ---------------------------------------------------------------------------

WEIGHT_SKILLS = 0.60
WEIGHT_SIMILARITY = 0.25
WEIGHT_SECTIONS = 0.15


@dataclass
class ScoreResult:
    overall_score: float
    verdict: str
    skill_score: float
    similarity_score: float
    section_score: float
    matched_skills: List[Dict[str, str]] = field(default_factory=list)
    missing_skills: List[Dict[str, str]] = field(default_factory=list)
    sections: List[SectionResult] = field(default_factory=list)
    tips: List[str] = field(default_factory=list)


def _verdict(score: float) -> str:
    if score >= 75:
        return "Strong match"
    if score >= 60:
        return "Good match"
    if score >= 40:
        return "Partial match"
    return "Weak match"


def score_resume(resume_text: str, job_description: str) -> ScoreResult:
    jd_skills = extract_skills(job_description)
    resume_skills = extract_skills(resume_text)

    matched = [
        {"skill": skill, "category": jd_skills[skill]}
        for skill in sorted(set(jd_skills) & set(resume_skills))
    ]
    missing = [
        {"skill": skill, "category": jd_skills[skill]}
        for skill in sorted(set(jd_skills) - set(resume_skills))
    ]

    similarity = tfidf_cosine(resume_text, job_description)
    similarity_score = round(similarity * 100, 1)

    if jd_skills:
        skill_score = round(100.0 * len(matched) / len(jd_skills), 1)
    else:
        # The JD named no taxonomy skills; lean on text similarity instead
        # of punishing the resume for an empty denominator.
        skill_score = similarity_score

    sections_present = detect_sections(resume_text)
    core_present = sum(1 for name in _CORE_SECTIONS if sections_present[name])
    section_score = round(100.0 * core_present / len(_CORE_SECTIONS), 1)

    overall = round(
        WEIGHT_SKILLS * skill_score
        + WEIGHT_SIMILARITY * similarity_score
        + WEIGHT_SECTIONS * section_score,
        1,
    )

    missing_names = [m["skill"] for m in missing]
    sections = [
        SectionResult(
            name=name,
            present=sections_present[name],
            feedback=_section_feedback(name, sections_present[name], resume_text, missing_names),
        )
        for name in _SECTION_HEADERS
    ]

    tips: List[str] = []
    if not jd_skills:
        tips.append(
            "No recognised taxonomy skills were found in the job description, "
            "so this score leans on overall text similarity. A more specific JD will give a sharper skill breakdown."
        )
    if missing:
        by_category: Dict[str, List[str]] = {}
        for item in missing:
            by_category.setdefault(item["category"], []).append(item["skill"])
        top = sorted(by_category.items(), key=lambda kv: -len(kv[1]))[:3]
        for category, skills in top:
            tips.append(
                f"Missing {category} skills from the job description: {', '.join(skills)}. "
                "Add any you genuinely have, with evidence in your experience bullets."
            )
    if not sections_present["Skills"]:
        tips.append("Add a dedicated Technical Skills section — it is the highest-value section for keyword matching.")
    if sections_present["Experience"] and not _METRIC_RE.search(resume_text):
        tips.append("Quantify your experience bullets (percentages, volumes, time saved) — metrics are what reviewers remember.")
    if overall >= 75:
        tips.append("This resume is well aligned with the posting. Tailor the summary's first line to mirror the job title before applying.")
    elif overall < 40:
        tips.append("The overlap with this posting is low. Either tailor the resume heavily toward the job's core skills or reconsider whether the role fits your background.")

    return ScoreResult(
        overall_score=overall,
        verdict=_verdict(overall),
        skill_score=skill_score,
        similarity_score=similarity_score,
        section_score=section_score,
        matched_skills=matched,
        missing_skills=missing,
        sections=sections,
        tips=tips,
    )
