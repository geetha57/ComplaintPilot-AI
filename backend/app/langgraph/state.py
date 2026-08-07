"""
The shared state object that flows through every node in the LangGraph
workflow. Each node reads what it needs from this dict and writes back
updates - LangGraph merges the updates into the running state.
"""
from typing import TypedDict, Optional, Literal


class ComplaintState(TypedDict, total=False):
    # --- Input ---
    raw_text: str                       # the user's chat message or extracted PDF text
    mode: Literal["new", "edit"]        # decided by the intent node
    previous_complaint: dict            # current form values (only used in edit mode)
    previous_risk: dict                 # current risk assessment values (edit mode)

    # --- Working data produced by nodes ---
    complaint_data: dict                # extracted/updated complaint fields
    risk_assessment: dict               # severity / priority / root cause / next action / summary
    reply: str                          # conversational acknowledgment shown in chat

    # --- Error handling ---
    error: Optional[str]
