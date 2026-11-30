"""
main.py
-------
Terminal runner. Test the whole graph here BEFORE building the UI.

Usage:
  put your resume in resume.txt and the job description in jd.txt, then
  python main.py
  python main.py --diagram     (prints a mermaid diagram of the graph)

Pattern to notice:
  invoke() runs until an interrupt -> get_state() tells us we're paused ->
  we ask the human -> invoke(Command(resume=...)) continues.
"""
import sys
import uuid
from pathlib import Path

from langgraph.types import Command

from graph import build_graph


def ask_fit_review(payload):
    print(f"\n=== FIT SCORE: {payload['fit_score']}/100 ===")
    for r in payload["match_results"]:
        print(f"- {r['type']}: {r['score']}  ({r['notes']})")
    gaps = payload["gaps"]
    print("\nGaps found:")
    for i, g in enumerate(gaps, 1):
        print(f"  {i}. {g}")
    choice = input(
        "\nNumbers of gaps you REALLY have (e.g. 1,3), Enter for none, 's' to stop: "
    ).strip().lower()
    if choice == "s":
        return {"action": "stop"}
    picked = []
    for part in choice.split(","):
        part = part.strip()
        if part.isdigit() and 1 <= int(part) <= len(gaps):
            picked.append(gaps[int(part) - 1])
    return {"action": "continue", "confirmed_skills": picked}


def ask_final_review(payload):
    print("\n=== TAILORED RESUME ===\n" + payload["tailored_resume"])
    print("\n=== COVER LETTER ===\n" + payload["cover_letter"])
    if not payload["critic_approved"]:
        print("\n(!) Critic still had issues:", payload["remaining_issues"])
    choice = input("\n'a' to approve, or type feedback for changes: ").strip()
    if choice.lower() == "a":
        return {"action": "approve"}
    return {"action": "revise", "feedback": choice}


def main():
    graph = build_graph()

    if "--diagram" in sys.argv:
        print(graph.get_graph().draw_mermaid())
        return

    resume_text = Path("resume.txt").read_text(encoding="utf-8")
    jd_text = Path("jd.txt").read_text(encoding="utf-8")

    config = {"configurable": {"thread_id": str(uuid.uuid4())}}
    graph.invoke(
        {"resume_text": resume_text, "jd_text": jd_text, "retry_count": 0},
        config,
    )

    while True:
        snap = graph.get_state(config)
        if not snap.next:          # nothing left to run -> finished
            break
        payload = snap.tasks[0].interrupts[0].value
        if payload["stage"] == "fit_review":
            answer = ask_fit_review(payload)
        else:
            answer = ask_final_review(payload)
        graph.invoke(Command(resume=answer), config)

    values = graph.get_state(config).values
    print("\n=== LOG ===")
    for line in values["logs"]:
        print("-", line)


if __name__ == "__main__":
    main()