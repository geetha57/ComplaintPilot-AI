"""
Individual LangGraph node functions. Each node takes the current
ComplaintState, does one job, and returns a dict of updates to merge
into the state.
"""
import json
from pathlib import Path

from app.langgraph.state import ComplaintState
from app.langgraph.groq_client import call_groq_json

PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"


def _load_prompt(name: str) -> str:
    return (PROMPTS_DIR / name).read_text()


# ---------------------------------------------------------------------------
# Node 1: Intent detection
# ---------------------------------------------------------------------------
def intent_node(state: ComplaintState) -> dict:
    """
    Decide whether this message is a brand-new complaint or a follow-up
    edit to an existing one already on screen. If the frontend already
    has complaint data loaded (previous_complaint is non-empty), we treat
    the message as an edit instruction; otherwise it's a new complaint.
    """
    has_previous = bool(state.get("previous_complaint")) and any(
        state["previous_complaint"].values()
    )
    mode = "edit" if has_previous else "new"
    return {"mode": mode}


# ---------------------------------------------------------------------------
# Node 2a: Extraction (new complaint)
# ---------------------------------------------------------------------------
def extract_node(state: ComplaintState) -> dict:
    prompt_template = _load_prompt("complaint_extractor.txt")
    prompt = prompt_template.format(raw_text=state["raw_text"])

    complaint_data = call_groq_json(prompt)
    reply = (
        "Complaint parsed successfully. I've extracted the product details, "
        "mapped the batch information, and I'm now running the initial risk assessment."
    )
    return {"complaint_data": complaint_data, "reply": reply}


# ---------------------------------------------------------------------------
# Node 2b: Edit (follow-up correction)
# ---------------------------------------------------------------------------
def edit_node(state: ComplaintState) -> dict:
    prompt_template = _load_prompt("edit_complaint.txt")
    prompt = prompt_template.format(
        current_json=json.dumps(state["previous_complaint"], indent=2),
        raw_text=state["raw_text"],
    )

    complaint_data = call_groq_json(prompt)
    reply = "Got it - I've updated the affected field(s) and kept everything else as is."
    return {"complaint_data": complaint_data, "reply": reply}


# ---------------------------------------------------------------------------
# Node 3: Risk assessment (runs after either extract or edit)
# ---------------------------------------------------------------------------
def risk_node(state: ComplaintState) -> dict:
    prompt_template = _load_prompt("risk_assessment.txt")
    prompt = prompt_template.format(
        complaint_json=json.dumps(state["complaint_data"], indent=2)
    )

    risk_assessment = call_groq_json(prompt)

    # Append a short risk summary onto the conversational reply
    existing_reply = state.get("reply", "")
    severity = risk_assessment.get("severity", "Unknown")
    addendum = f" Suggested severity: {severity}."
    return {"risk_assessment": risk_assessment, "reply": existing_reply + addendum}
