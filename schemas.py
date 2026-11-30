"""
schemas.py
----------
Pydantic models for STRUCTURED OUTPUT. Instead of parsing messy text,
we ask the LLM to fill these fields, so the graph can read them safely
(e.g. critic verdict decides the loop).
"""
from pydantic import BaseModel, Field


class JDAnalysis(BaseModel):
    role_title: str
    required_skills: list[str] = Field(description="Must-have skills")
    nice_to_have_skills: list[str]
    experience_level: str = Field(description="e.g. fresher, 0-2 years")
    keywords: list[str] = Field(description="Important keywords an ATS may look for")


class ResumeProfile(BaseModel):
    skills: list[str]
    projects: list[str] = Field(description="One short line per project")
    education: str
    experience_summary: str = Field(description="Internships/work in 1-2 lines, or 'none'")


class MatchResult(BaseModel):
    score: int = Field(description="0 to 100")
    missing: list[str] = Field(description="Things the job wants that the resume lacks")
    notes: str = Field(description="1-2 short sentences")


class CriticVerdict(BaseModel):
    approved: bool
    issues: list[str] = Field(description="Invented claims found. Empty if approved.")