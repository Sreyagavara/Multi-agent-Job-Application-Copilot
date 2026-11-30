"""
nodes/human.py
--------------
HUMAN-IN-THE-LOOP using interrupt().

How it works:
  1. interrupt(payload) PAUSES the graph and shows payload to the caller.
  2. The caller runs graph.invoke(Command(resume=answer), config).
  3. interrupt() then RETURNS that answer and the node continues.

Important: when resumed, the node restarts from its first line, so do
nothing risky (like LLM calls or writes) BEFORE the interrupt line.
This needs a checkpointer (MemorySaver, set in graph.py).
"""
from langgraph.types import interrupt


def human_checkpoint_1(state):
    answer = interrupt({
        "stage": "fit_review",
        "fit_score": state["fit_score"],
        "gaps": state["gaps"],
        "match_results": state["match_results"],
    })
    # answer example: {"action": "continue", "confirmed_skills": ["Docker"]}
    return {
        "human_decision": answer.get("action", "continue"),
        "confirmed_skills": answer.get("confirmed_skills", []),
        "logs": [f"Checkpoint 1: {answer.get('action', 'continue')}"],
    }


def human_checkpoint_2(state):
    answer = interrupt({
        "stage": "final_review",
        "tailored_resume": state["tailored_resume"],
        "cover_letter": state["cover_letter"],
        "critic_approved": state.get("critic_approved", False),
        "remaining_issues": state.get("last_critic_feedback", ""),
    })
    # answer example: {"action": "approve"} or {"action": "revise", "feedback": "..."}
    if answer.get("action") == "approve":
        return {"human_decision": "approve", "logs": ["Checkpoint 2: approved"]}

    return {
        "human_decision": "revise",
        "human_feedback": answer.get("feedback", ""),
        "retry_count": 0,              # give the loop a fresh set of retries
        "last_critic_feedback": "",    # old critic notes are no longer relevant
        "logs": ["Checkpoint 2: revision requested"],
    }