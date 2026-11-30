"""
graph.py
--------
Wires all nodes together. Read this file top to bottom to see the flow.

NOTE: a node name cannot be the same as a state key, that's why the node
is called "cover_letter_writer" (state key is "cover_letter").
"""
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from nodes.human import human_checkpoint_1, human_checkpoint_2
from nodes.matching import experience_matcher, fit_report, keyword_matcher, skills_matcher
from nodes.parsing import jd_analyzer, resume_parser
from nodes.tailoring import cover_letter_writer, critic, tailor
from state import CopilotState

MAX_RETRIES = 3


# ---------- routing functions (used by conditional edges) ----------
def route_after_checkpoint_1(state):
    return "stop" if state.get("human_decision") == "stop" else "tailor"


def route_after_critic(state):
    # go forward if approved, OR if we ran out of retries (don't loop forever)
    if state["critic_approved"] or state["retry_count"] >= MAX_RETRIES:
        return "cover_letter_writer"
    return "tailor"


def route_after_checkpoint_2(state):
    return "approve" if state.get("human_decision") == "approve" else "tailor"


# ---------- build ----------
def build_graph():
    b = StateGraph(CopilotState)

    b.add_node("jd_analyzer", jd_analyzer)
    b.add_node("resume_parser", resume_parser)
    b.add_node("skills_matcher", skills_matcher)
    b.add_node("experience_matcher", experience_matcher)
    b.add_node("keyword_matcher", keyword_matcher)
    b.add_node("fit_report", fit_report)
    b.add_node("human_checkpoint_1", human_checkpoint_1)
    b.add_node("tailor", tailor)
    b.add_node("critic", critic)
    b.add_node("cover_letter_writer", cover_letter_writer)
    b.add_node("human_checkpoint_2", human_checkpoint_2)

    # PARALLEL 1: two nodes start together
    b.add_edge(START, "jd_analyzer")
    b.add_edge(START, "resume_parser")

    # JOIN + PARALLEL 2: matchers start only after BOTH parsers are done
    matchers = ["skills_matcher", "experience_matcher", "keyword_matcher"]
    for m in matchers:
        b.add_edge(["jd_analyzer", "resume_parser"], m)

    # JOIN: fit_report waits for ALL three matchers
    b.add_edge(matchers, "fit_report")
    b.add_edge("fit_report", "human_checkpoint_1")

    b.add_conditional_edges(
        "human_checkpoint_1", route_after_checkpoint_1,
        {"stop": END, "tailor": "tailor"},
    )

    # THE LOOP
    b.add_edge("tailor", "critic")
    b.add_conditional_edges(
        "critic", route_after_critic,
        {"tailor": "tailor", "cover_letter_writer": "cover_letter_writer"},
    )

    b.add_edge("cover_letter_writer", "human_checkpoint_2")
    b.add_conditional_edges(
        "human_checkpoint_2", route_after_checkpoint_2,
        {"approve": END, "tailor": "tailor"},
    )

    # checkpointer is REQUIRED for interrupt() to work
    return b.compile(checkpointer=MemorySaver())