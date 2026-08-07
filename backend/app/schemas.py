"""
Pydantic schemas used for request/response validation across the API.
"""
from typing import Optional
from pydantic import BaseModel


class ComplaintFields(BaseModel):
    """The structured complaint form fields the AI extracts/edits."""
    customer_name: Optional[str] = None
    product_name: Optional[str] = None
    strength: Optional[str] = None
    batch_number: Optional[str] = None
    manufacturing_date: Optional[str] = None
    expiry_date: Optional[str] = None
    affected_quantity: Optional[str] = None
    complaint_category: Optional[str] = None
    complaint_description: Optional[str] = None


class RiskAssessment(BaseModel):
    """The AI-generated risk assessment fields."""
    severity: Optional[str] = None
    priority: Optional[str] = None
    possible_root_cause: Optional[str] = None
    next_action: Optional[str] = None
    summary: Optional[str] = None


class ChatRequest(BaseModel):
    """Incoming chat message from the user, plus current form state (for edits)."""
    message: str
    current_state: Optional[ComplaintFields] = None
    current_risk: Optional[RiskAssessment] = None


class ChatResponse(BaseModel):
    """What the AI Copilot sends back: a chat reply + updated structured data."""
    reply: str
    complaint_data: ComplaintFields
    risk_assessment: RiskAssessment


class SaveComplaintRequest(BaseModel):
    """Payload sent when the user clicks 'Commit to QMS Ledger'."""
    complaint_data: ComplaintFields
    risk_assessment: RiskAssessment
    pdf_name: Optional[str] = None


class ComplaintOut(SaveComplaintRequest):
    id: int
    status: str

    class Config:
        from_attributes = True


class ComplaintRecordOut(BaseModel):
    """
    Flat schema matching the actual SQLAlchemy Complaint row shape.
    Used for save/list/get responses, since the ORM object stores every
    field directly (customer_name, severity, etc.) rather than nested
    under complaint_data/risk_assessment like the request schemas do.
    """
    id: int
    customer_name: Optional[str] = None
    product_name: Optional[str] = None
    strength: Optional[str] = None
    batch_number: Optional[str] = None
    manufacturing_date: Optional[str] = None
    expiry_date: Optional[str] = None
    affected_quantity: Optional[str] = None
    complaint_category: Optional[str] = None
    complaint_description: Optional[str] = None
    severity: Optional[str] = None
    priority: Optional[str] = None
    possible_root_cause: Optional[str] = None
    next_action: Optional[str] = None
    summary: Optional[str] = None
    pdf_name: Optional[str] = None
    status: str

    class Config:
        from_attributes = True
