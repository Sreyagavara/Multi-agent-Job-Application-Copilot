"""
state.py
--------
The shared "whiteboard" of the graph. Every node reads from it and
returns a small dict with only the keys it wants to update.

REDUCERS (Annotated[list, operator.add]):
  Normally, if two nodes write the same key, the last one overwrites.
  With operator.add, new items get APPENDED instead. We need this for
  nodes that run in parallel (the 3 matchers all write to match_results)
  and for lists that should keep history (critic_issues, logs).
"""
import operator
from typing import Annotated, TypedDict


class CopilotState(TypedDict, total=False):
    # ---------- inputs ----------
    resume_text: str
    jd_text: str

    # ---------- step 1: parsing (parallel) ----------
    jd_analysis: dict        # required skills, keywords, level...
    resume_profile: dict     # skills, projects, education...

    # ---------- step 2: matching (parallel) ----------
    match_results: Annotated[list, operator.add]   # reducer: 3 matchers append
    fit_score: int
    gaps: list               # things the JD wants but resume lacks

    # ---------- human checkpoint 1 ----------
    human_decision: str      # "continue" / "stop" (cp1), "approve" / "revise" (cp2)
    confirmed_skills: list   # gaps the user says are REAL skills they have

    # ---------- tailor <-> critic loop ----------
    tailored_resume: str
    retry_count: int
    critic_approved: bool
    last_critic_feedback: str                       # only the latest feedback (overwrites)
    critic_issues: Annotated[list, operator.add]    # reducer: full history across retries

    # ---------- final ----------
    cover_letter: str
    human_feedback: str      # feedback from human checkpoint 2

    logs: Annotated[list, operator.add]             # reducer: step-by-step log