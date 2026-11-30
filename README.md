Markdown
# Job Application Copilot

A multi-agent AI workflow built with **LangGraph**, **FastAPI**, and **LLMs** that evaluates resume-to-job compatibility, verifies skill gaps with human-in-the-loop checkpoints, and generates grounded, tailored resumes and cover letters without fabricating experience[cite: 1, 2, 5].

---

## Overview

Job Application Copilot guides candidates through a structured 4-step pipeline designed to keep AI-assisted applications accurate, transparent, and user-controlled[cite: 2, 3]:

1. **Upload:** Upload a resume (`PDF` or `TXT`) and provide a target job description via file upload or pasted text[cite: 3, 4].
2. **Fit Review:** Calculates an overall fit score alongside category breakdowns (**Experience**, **Keywords**, and **Skills**) and highlights missing requirements so the user can confirm only the skills they genuinely possess[cite: 5].
3. **Review Results:** Generates a tailored resume and cover letter side-by-side with direct inline editing and an AI revision prompt for iterative refinements[cite: 2].
4. **Done:** Provides one-click copy and download actions for the finalized documents along with a collapsible agent **Run log** for execution transparency[cite: 6].

---

## Key Features

- **Multi-Agent Orchestration (LangGraph):** Separates fit scoring, gap detection, resume tailoring, cover letter drafting, and revision handling into stateful graph nodes.
- **Zero-Hallucination Guardrails:** Strictly prohibits inventing roles, metrics, or unverified skills—incorporating only confirmed candidate background and user-approved gap selections[cite: 2, 5].
- **Human-in-the-Loop Checkpoints:** Pauses execution after fit analysis so candidates can decide whether to proceed, select true skills from detected gaps, and request targeted revisions before final approval[cite: 2, 5].
- **Multi-Format Input & Export:** Supports `PDF` and `TXT` uploads as well as raw text input, with instant clipboard copy and file download on completion[cite: 3, 6].
- **Execution Run Log:** Exposes step-by-step workflow traces directly in the UI for debugging and auditability[cite: 6].

---

## Architecture & Workflow

[1. Upload Resume & JD]
│
▼
[Fit & Gap Analysis Agent] ──► Calculates Fit Score (Experience / Keywords / Skills)
│
▼
[2. Human-in-the-Loop Checkpoint] ──► User verifies real skills or stops early
│
▼
[Resume Tailoring & Cover Letter Agents] ──► Grounded document generation
│
▼
[3. Review & Revision Loop] ◄──► User edits directly or requests LLM changes
│
▼
[4. Final Export & Run Log]


---

## Tech Stack

- **Agent Orchestration:** LangGraph, LangChain
- **Backend API:** Python, FastAPI, Pydantic, Uvicorn[cite: 1]
- **Frontend UI:** HTML/CSS/JavaScript (4-step interactive workflow)[cite: 3]
- **LLM Integration:** Configurable LLM provider via `.env`[cite: 1]

---

## Screenshots

### 1. Upload Resume & Job Description
Upload `PDF`/`TXT` documents or paste text directly into the workspace[cite: 3, 4].

![Upload Interface](screenshots/01-upload-empty.png)
![Populated Inputs](screenshots/02-upload-filled.png)

### 2. Fit Score & Gap Verification
Evaluates alignment across Experience, Keywords, and Skills while letting you select only verified skills[cite: 5].

![Fit Review](screenshots/03-fit-review.png)

### 3. Side-by-Side Review & Iterative Refinement
Inspect the tailored resume and cover letter, edit directly, or instruct the AI to adjust structure and tone[cite: 2].

![Review Results](screenshots/04-review-results.png)

### 4. Final Output & Agent Run Log
Copy or download the approved documents and inspect the underlying execution trace[cite: 6].

![Final Output](screenshots/05-final-output.png)

---

## Getting Started

### Prerequisites

- Python 3.11+
- An API key for your configured LLM provider

### Installation

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/](https://github.com/)<your-username>/job_copilot.git
   cd job_copilot
Create and activate a virtual environment:

Bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
Install dependencies:

Bash
pip install -r requirements.txt
Configure environment variables:
Create a .env file in the root directory and add your API credentials:

Code snippet
OPENAI_API_KEY=your_api_key_here
# Add any other model or provider keys configured in your project
Run the application:

Bash
uvicorn main:app --reload
Open your browser and navigate to http://127.0.0.1:8000.
