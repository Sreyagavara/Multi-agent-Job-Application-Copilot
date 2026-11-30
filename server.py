"""
server.py
---------
A small FastAPI backend so the HTML page can talk to the LangGraph graph.

Run:   python server.py
Open:  http://localhost:8000

Three endpoints:
  GET  /            -> serves static/index.html
  POST /api/start   -> uploads resume + JD, runs the graph until the first pause
  POST /api/resume  -> sends the human's answer (Command(resume=...)) and runs on

Both POST endpoints return the same shape, so the page has one render() function:
  {"status": "paused", "payload": {...}}   graph is waiting at a human checkpoint
  {"status": "done",   "result": {...}}    graph finished

These are plain `def` (not async) on purpose: graph.invoke() blocks, and
FastAPI runs plain def endpoints in a thread pool so the server stays responsive.
"""
import io
import uuid
from pathlib import Path
from typing import Optional

import uvicorn
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from langgraph.types import Command
from pydantic import BaseModel
from pypdf import PdfReader

from graph import build_graph

BASE_DIR = Path(__file__).parent
app = FastAPI(title="Job Application Copilot")

# ONE graph for the whole server. Its MemorySaver keeps paused runs alive,
# keyed by thread_id. (Restarting the server clears them.)
graph = build_graph()


class AnswerBody(BaseModel):
    thread_id: str
    answer: dict


def extract_text(upload: Optional[UploadFile]) -> str:
    """Read text from an uploaded PDF or TXT file."""
    if upload is None or not upload.filename:
        return ""
    data = upload.file.read()
    if upload.filename.lower().endswith(".pdf"):
        reader = PdfReader(io.BytesIO(data))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    return data.decode("utf-8", errors="ignore")


def current_status(thread_id: str) -> dict:
    """Look at the saved graph state and tell the page what to show next."""
    config = {"configurable": {"thread_id": thread_id}}
    snap = graph.get_state(config)
    if not snap.values:
        raise HTTPException(404, "Unknown run. Please start again.")

    if snap.next:
        if snap.tasks and snap.tasks[0].interrupts:
            payload = snap.tasks[0].interrupts[0].value
            return {"thread_id": thread_id, "status": "paused", "payload": payload}
        raise HTTPException(500, "The run stopped unexpectedly. Please start again.")

    v = snap.values
    return {
        "thread_id": thread_id,
        "status": "done",
        "result": {
            "stopped": v.get("human_decision") == "stop",
            "fit_score": v.get("fit_score"),
            "tailored_resume": v.get("tailored_resume", ""),
            "cover_letter": v.get("cover_letter", ""),
            "critic_issues": v.get("critic_issues", []),
            "logs": v.get("logs", []),
        },
    }


@app.get("/")
def home():
    return FileResponse(BASE_DIR / "static" / "index.html")


@app.post("/api/start")
def start(
    resume_text: str = Form(""),
    jd_text: str = Form(""),
    resume_file: Optional[UploadFile] = File(None),
    jd_file: Optional[UploadFile] = File(None),
):
    resume = extract_text(resume_file) or resume_text
    jd = extract_text(jd_file) or jd_text
    if not resume.strip() or not jd.strip():
        raise HTTPException(
            400,
            "Need both a resume and a job description. "
            "If your PDF is a scan, paste the text instead.",
        )

    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    try:
        graph.invoke({"resume_text": resume, "jd_text": jd, "retry_count": 0}, config)
    except Exception as e:
        raise HTTPException(500, f"Something went wrong while analyzing: {e}")
    return current_status(thread_id)


@app.post("/api/resume")
def resume_run(body: AnswerBody):
    config = {"configurable": {"thread_id": body.thread_id}}
    if not graph.get_state(config).values:
        raise HTTPException(404, "Unknown run (the server may have restarted). Please start again.")
    try:
        graph.invoke(Command(resume=body.answer), config)
    except Exception as e:
        raise HTTPException(500, f"Something went wrong: {e}")
    return current_status(body.thread_id)


if __name__ == "__main__":
    # No reload=True: reloading would wipe the paused runs held in memory.
    uvicorn.run(app, host="127.0.0.1", port=8000)