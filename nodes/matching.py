"""
nodes/matching.py
-----------------
STEP 2 - three matchers run IN PARALLEL, then fit_report combines them.

Each matcher returns ONE item inside a list: {"match_results": [ {...} ]}
The reducer (operator.add) in state.py joins the 3 lists into one.

Note: keyword_matcher uses NO LLM. Not every node needs a model,
plain Python is free and faster.
"""
from llm import fast_llm
from schemas import MatchResult


def skills_matcher(state):
    jd = state["jd_analysis"]
    profile = state["resume_profile"]
    llm = fast_llm().with_structured_output(MatchResult)
    result = llm.invoke(
        "Compare the candidate's skills with the job's skills.\n"
        f"Required skills: {jd['required_skills']}\n"
        f"Nice-to-have skills: {jd['nice_to_have_skills']}\n"
        f"Candidate skills: {profile['skills']}\n\n"
        "Give a score from 0 to 100. In 'missing', list only REQUIRED skills "
        "the candidate does not have. Keep notes short."
    )
    return {
        "match_results": [{"type": "skills", **result.model_dump()}],
        "logs": ["Skills matched"],
    }


def experience_matcher(state):
    jd = state["jd_analysis"]
    profile = state["resume_profile"]
    llm = fast_llm().with_structured_output(MatchResult)
    result = llm.invoke(
        "Check if the candidate's experience and projects suit this role.\n"
        f"Role: {jd['role_title']} ({jd['experience_level']})\n"
        f"Candidate experience: {profile['experience_summary']}\n"
        f"Candidate projects: {profile['projects']}\n"
        f"Candidate education: {profile['education']}\n\n"
        "Give a score from 0 to 100. In 'missing', list experience areas the "
        "role needs but the candidate does not show. Keep notes short."
    )
    return {
        "match_results": [{"type": "experience", **result.model_dump()}],
        "logs": ["Experience matched"],
    }


def keyword_matcher(state):
    keywords = state["jd_analysis"]["keywords"]
    resume = state["resume_text"].lower()
    found = [k for k in keywords if k.lower() in resume]
    missing = [k for k in keywords if k.lower() not in resume]
    score = round(100 * len(found) / len(keywords)) if keywords else 0
    return {
        "match_results": [{
            "type": "keywords",
            "score": score,
            "missing": missing,
            "notes": f"{len(found)} of {len(keywords)} keywords found in resume",
        }],
        "logs": ["Keywords matched"],
    }


def fit_report(state):
    """Fan-in node: runs only after all 3 matchers finish."""
    results = state["match_results"]
    scores = [r["score"] for r in results]
    fit_score = round(sum(scores) / len(scores))

    gaps = []
    for r in results:
        for item in r["missing"]:
            if item.lower() not in [g.lower() for g in gaps]:
                gaps.append(item)

    return {
        "fit_score": fit_score,
        "gaps": gaps,
        "logs": [f"Fit report ready: {fit_score}/100, {len(gaps)} gaps"],
    }