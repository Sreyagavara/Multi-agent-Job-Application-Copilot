"""
nodes/parsing.py
----------------
STEP 1 - two nodes that run IN PARALLEL (both start from START).
They write to different keys, so no conflict.
"""
from llm import fast_llm
from schemas import JDAnalysis, ResumeProfile


def jd_analyzer(state):
    llm = fast_llm().with_structured_output(JDAnalysis)
    result = llm.invoke(
        "Analyze this job description. Extract the role title, required skills, "
        "nice-to-have skills, experience level and important keywords.\n\n"
        f"{state['jd_text']}"
    )
    return {"jd_analysis": result.model_dump(), "logs": ["JD analyzed"]}


def resume_parser(state):
    llm = fast_llm().with_structured_output(ResumeProfile)
    result = llm.invoke(
        "Extract a structured profile from this resume. "
        "Only use what is written in the resume. Do not add anything.\n\n"
        f"{state['resume_text']}"
    )
    return {"resume_profile": result.model_dump(), "logs": ["Resume parsed"]}