"""
nodes/tailoring.py
------------------
The LOOP: tailor -> critic -> (back to tailor OR forward to cover letter).
The routing decision lives in graph.py (route_after_critic).
"""
from llm import fast_llm, writer_llm
from schemas import CriticVerdict


def tailor(state):
    jd = state["jd_analysis"]

    extra = ""
    if state.get("last_critic_feedback"):
        extra += f"\nFix these problems from the last attempt: {state['last_critic_feedback']}"
    if state.get("human_feedback"):
        extra += f"\nThe candidate also asked for: {state['human_feedback']}"

    prompt = (
        "Rewrite this resume so it fits the job better.\n\n"
        "STRICT RULES:\n"
        "- Use ONLY facts already in the original resume or in the confirmed skills list.\n"
        "- Do NOT invent skills, tools, projects, companies, numbers or achievements.\n"
        "- You may reword bullets, reorder sections, and move relevant skills up.\n"
        "- Use keywords from the job where they truly apply.\n"
        "- Keep it concise, plain text, simple wording.\n\n"
        f"Job role: {jd['role_title']}\n"
        f"Required skills: {jd['required_skills']}\n"
        f"Keywords: {jd['keywords']}\n"
        f"Confirmed extra skills (candidate really has these): {state.get('confirmed_skills', [])}\n"
        f"{extra}\n\n"
        f"ORIGINAL RESUME:\n{state['resume_text']}"
    )
    text = writer_llm().invoke(prompt).content
    attempt = state.get("retry_count", 0) + 1
    return {
        "tailored_resume": text,
        "retry_count": attempt,
        "logs": [f"Tailor attempt {attempt}"],
    }


def critic(state):
    llm = fast_llm().with_structured_output(CriticVerdict)
    verdict = llm.invoke(
        "You are a strict resume checker. Compare the ORIGINAL resume with the "
        "TAILORED resume.\n"
        "Flag any skill, tool, project, company, number or achievement in the "
        "tailored resume that is NOT in the original resume or the confirmed "
        "skills list. Rewording is fine; inventing is not.\n"
        "Set approved=true only if there are no invented claims.\n\n"
        f"Confirmed skills: {state.get('confirmed_skills', [])}\n\n"
        f"ORIGINAL RESUME:\n{state['resume_text']}\n\n"
        f"TAILORED RESUME:\n{state['tailored_resume']}"
    )
    attempt = state["retry_count"]
    return {
        "critic_approved": verdict.approved,
        "critic_issues": [f"Attempt {attempt}: {i}" for i in verdict.issues],
        "last_critic_feedback": "; ".join(verdict.issues),
        "logs": [f"Critic attempt {attempt}: {'approved' if verdict.approved else 'rejected'}"],
    }


def cover_letter_writer(state):
    jd = state["jd_analysis"]
    prompt = (
        f"Write a short cover letter (150-200 words) for the role: {jd['role_title']}.\n"
        "Use only facts from the resume below. Simple, natural, human tone. "
        "No buzzwords, no dramatic lines.\n\n"
        f"RESUME:\n{state['tailored_resume']}"
    )
    text = writer_llm().invoke(prompt).content
    return {"cover_letter": text, "logs": ["Cover letter written"]}