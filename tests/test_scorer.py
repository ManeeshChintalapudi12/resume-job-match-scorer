"""Unit tests for the scoring engine (no HTTP involved)."""

from app.scorer import (
    detect_sections,
    extract_skills,
    score_resume,
    tfidf_cosine,
)

RESUME = """
Maneesh Chintalapudi
Frisco, TX

Professional Summary
Full-stack software engineer with experience in C#, ASP.NET Core, React and
Python, building web applications and AI features.

Technical Skills
C#, ASP.NET Core, Web API, Entity Framework Core, React, TypeScript,
Python, FastAPI, SQL Server, PostgreSQL, Azure, Docker, Git, LangChain, RAG

Experience
Software Engineer - Humana (Contract), Dallas, TX
- Built ASP.NET Core Web API services used by 10,000+ users.
- Improved query performance by 15% and reached 90% test coverage with xUnit.
- Integrated Kafka messaging processing 1,000+ messages per second.

Education
Master of Science in Computer Engineering, Oklahoma Christian University

Projects
Banking Policy Retrieval Assistant - RAG pipeline with FastAPI and ChromaDB.

Certifications
AWS Certified AI Practitioner
"""

JOB_DESCRIPTION = """
Full Stack Software Engineer

We are looking for a full-stack engineer to build web applications with
C#, ASP.NET Core, Web API, React and TypeScript. You will design REST APIs,
work with SQL Server and PostgreSQL, deploy to Azure with Docker and CI/CD,
and write unit tests with xUnit. Experience with Python and FastAPI is a
plus. Knowledge of Kubernetes and Terraform is desirable.
"""


def test_extract_skills_finds_dotnet_stack():
    skills = extract_skills(RESUME)
    for expected in ["C#", "ASP.NET Core", "React", "Python", "FastAPI", "Azure", "Docker"]:
        assert expected in skills


def test_extract_skills_sql_does_not_match_inside_mysql():
    skills = extract_skills("I only used MySQL in that role.")
    assert "MySQL" in skills
    assert "SQL" not in skills


def test_extract_skills_handles_csharp_spellings():
    assert "C#" in extract_skills("Languages: C Sharp and Python")
    assert "C#" in extract_skills("Languages: csharp")


def test_tfidf_identical_texts_score_one():
    assert tfidf_cosine(RESUME, RESUME) == 1.0


def test_tfidf_unrelated_texts_score_low():
    score = tfidf_cosine(
        "banana bread recipe with flour sugar butter eggs oven baking",
        "kubernetes docker azure pipelines deployment containers clusters",
    )
    assert score < 0.2


def test_detect_sections():
    sections = detect_sections(RESUME)
    assert sections["Summary"] is True
    assert sections["Experience"] is True
    assert sections["Skills"] is True
    assert sections["Education"] is True
    assert sections["Projects"] is True
    assert sections["Certifications"] is True


def test_score_resume_happy_path():
    result = score_resume(RESUME, JOB_DESCRIPTION)
    assert 0 <= result.overall_score <= 100
    assert result.overall_score >= 60  # the resume covers most of this JD
    matched = {m["skill"] for m in result.matched_skills}
    assert {"C#", "ASP.NET Core", "React", "FastAPI"} <= matched
    missing = {m["skill"] for m in result.missing_skills}
    assert "Kubernetes" in missing
    assert "Terraform" in missing
    # Matched and missing partition the JD's skills.
    assert not (matched & missing)


def test_score_resume_weak_match_scores_low():
    weak_resume = (
        "Summary\nRetail associate with cashier experience.\n\n"
        "Experience\nCashier - Grocery Store\nHandled payments and stocked shelves.\n\n"
        "Skills\nCustomer service, cash handling, inventory.\n\n"
        "Education\nHigh school diploma."
    )
    result = score_resume(weak_resume, JOB_DESCRIPTION)
    assert result.overall_score < 40
    assert result.verdict == "Weak match"


def test_score_resume_reports_all_sections():
    result = score_resume(RESUME, JOB_DESCRIPTION)
    names = [s.name for s in result.sections]
    assert names == ["Summary", "Experience", "Skills", "Education", "Projects", "Certifications"]
    assert all(s.feedback for s in result.sections)
