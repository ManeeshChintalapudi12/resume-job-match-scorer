# Resume–Job Match Scorer

**Paste a resume and a job description — get a 0–100 match score, the skills you match, the skills you're missing, and section-by-section feedback. Runs fully locally with Python + FastAPI: no API keys, no paid services, nothing leaves your machine.**

Built by **Maneesh Chintalapudi** — Full-Stack .NET Developer & AI Engineer, Dallas-Fort Worth, TX.

---

## Why I built this

When you apply to dozens of roles, every job description asks for a slightly different mix of skills. This tool answers the question *"how well does my resume actually line up with this posting?"* in about a second — and, more importantly, shows **why**: which required skills are missing, which resume sections are weak, and what to fix first. It is the same check a recruiter's ATS performs, made transparent.

## How the score works

The overall score is a weighted blend of three explainable components:

| Component | Weight | What it measures |
|---|---|---|
| **Skill coverage** | 60% | Share of the job description's skills (from a built-in taxonomy of 74 software-engineering skills) that also appear in the resume |
| **Text similarity** | 25% | TF-IDF cosine similarity between the resume and the job description, implemented with the Python standard library |
| **Section completeness** | 15% | Whether the resume has the core sections parsers look for: Summary, Experience, Skills, Education |

Skill matching is boundary-aware (so `SQL` doesn't falsely match inside `MySQL`) and alias-aware (`C Sharp`, `csharp`, and `C#` are the same skill). The taxonomy covers Languages, .NET, Frontend, Backend & APIs, Databases, Cloud & DevOps, AI & Data (including RAG, LangChain, embeddings and vector databases), and Testing & Practices.

## Features

- **Web UI** — paste text or load `.txt`/`.md` files, see the score, matched/missing skill chips, per-section feedback, and top tips
- **`POST /score` API** — structured JSON breakdown for programmatic use
- **`GET /skills`** — the full skills taxonomy the scorer recognises
- **Strict input validation** — empty, whitespace-only, or too-short inputs return clear `422` errors instead of a meaningless score (whitespace is stripped *before* length checks run)
- **Section feedback** — detects Summary / Experience / Skills / Education / Projects / Certifications and comments on each, including whether experience bullets contain quantified results

## Tech stack

- **Python 3.12** + **FastAPI** + **Pydantic v2**
- TF-IDF implemented from scratch with the standard library (`re`, `math`, `collections`) — no ML dependencies
- Vanilla HTML/CSS/JS frontend served by FastAPI (no build step)
- **pytest** + FastAPI `TestClient` — 18 tests covering the scoring engine and the API

## Run it locally

```bash
git clone https://github.com/ManeeshChintalapudi12/resume-job-match-scorer.git
cd resume-job-match-scorer

python -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install -r requirements.txt

uvicorn app.main:app --reload
```

Open **http://127.0.0.1:8000** for the web UI, or **http://127.0.0.1:8000/docs** for the interactive API docs.

## API example

```bash
curl -X POST http://127.0.0.1:8000/score \
  -H "Content-Type: application/json" \
  -d '{
    "resume_text": "Professional Summary\nFull-stack engineer skilled in C#, ASP.NET Core, React, Python and FastAPI.\n\nTechnical Skills\nC#, ASP.NET Core, Web API, React, TypeScript, Python, FastAPI, SQL Server, Azure, Docker, xUnit, LangChain, RAG\n\nExperience\nSoftware Engineer - Built Web API services used by 10,000+ users; improved performance by 15%.\n\nEducation\nMS in Computer Engineering\n\nProjects\nRAG assistant built with FastAPI and ChromaDB.",
    "job_description": "Full Stack Software Engineer: build applications with C#, ASP.NET Core, Web API, React, TypeScript, SQL Server and Azure. Docker and CI/CD required. Kubernetes and Terraform desirable. Python and FastAPI a plus."
  }'
```

Response (trimmed):

```json
{
  "overall_score": 73.2,
  "verdict": "Good match",
  "skill_score": 78.6,
  "similarity_score": 44.0,
  "section_score": 100.0,
  "matched_skills": [
    {"skill": "ASP.NET Core", "category": ".NET"},
    {"skill": "C#", "category": "Languages"},
    {"skill": "FastAPI", "category": "Backend & APIs"},
    {"skill": "React", "category": "Frontend"}
  ],
  "missing_skills": [
    {"skill": "CI/CD", "category": "Cloud & DevOps"},
    {"skill": "Kubernetes", "category": "Cloud & DevOps"},
    {"skill": "Terraform", "category": "Cloud & DevOps"}
  ],
  "sections": [
    {"name": "Summary", "present": true, "feedback": "Summary section found — make sure it names the role you are targeting…"},
    {"name": "Experience", "present": true, "feedback": "Experience section found and it includes quantified results…"}
  ],
  "tips": [
    "Missing Cloud & DevOps skills from the job description: CI/CD, Kubernetes, Terraform. Add any you genuinely have, with evidence in your experience bullets."
  ]
}
```

## Project layout

```
resume-job-match-scorer/
├── app/
│   ├── main.py        # FastAPI app: /, /health, /skills, /score
│   ├── models.py      # Pydantic request/response models + validation
│   ├── scorer.py      # Skill extraction, TF-IDF similarity, section checks, scoring
│   └── taxonomy.py    # 74-skill taxonomy for software roles, with aliases
├── static/
│   └── index.html     # Web UI (vanilla HTML/CSS/JS, no build step)
├── tests/
│   ├── test_scorer.py # Scoring-engine unit tests
│   └── test_api.py    # API tests (happy path + validation errors)
├── requirements.txt
└── requirements-dev.txt
```

## Run the tests

```bash
pip install -r requirements-dev.txt
pytest -q
```

## What I'd add next

- **PDF/DOCX resume parsing** so users can upload real resume files, not just text
- **Optional semantic matching** with sentence embeddings (behind a flag, with the current TF-IDF path as the no-dependency fallback)
- **Weighted skills** — skills in a JD's "required" section counting more than "nice to have"
- **Per-bullet suggestions** — pointing at the exact experience bullet a missing skill should be evidenced in
- **A Dockerfile** for one-command deployment

## License

MIT
