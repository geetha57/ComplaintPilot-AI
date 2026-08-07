"""
API routes for the AI Copilot complaint system.
"""
import os
import shutil
import uuid

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Complaint
from app.schemas import (
    ChatRequest,
    ChatResponse,
    SaveComplaintRequest,
    ComplaintRecordOut,
    ComplaintFields,
    RiskAssessment,
)
from app.pdf_utils import extract_text_from_pdf
from app.langgraph.workflow import complaint_graph
from app.config import settings

router = APIRouter()


def _run_graph(raw_text: str, previous_complaint: dict, previous_risk: dict) -> dict:
    """Helper that invokes the compiled LangGraph workflow with a given input."""
    result = complaint_graph.invoke(
        {
            "raw_text": raw_text,
            "previous_complaint": previous_complaint or {},
            "previous_risk": previous_risk or {},
        }
    )
    return result


@router.get("/")
def health_check():
    return {"status": "ok", "message": "AIVOA Complaint Copilot API is running"}


@router.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest):
    """
    Main AI Copilot endpoint. Send a natural-language complaint or a
    follow-up correction, along with the current form state (if any),
    and get back a chat reply plus updated structured data.
    """
    previous_complaint = payload.current_state.model_dump() if payload.current_state else {}
    previous_risk = payload.current_risk.model_dump() if payload.current_risk else {}

    try:
        result = _run_graph(payload.message, previous_complaint, previous_risk)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI processing failed: {str(e)}")

    return ChatResponse(
        reply=result.get("reply", ""),
        complaint_data=ComplaintFields(**result.get("complaint_data", {})),
        risk_assessment=RiskAssessment(**result.get("risk_assessment", {})),
    )


@router.post("/upload-pdf", response_model=ChatResponse)
def upload_pdf(file: UploadFile = File(...)):
    """
    Upload a complaint PDF. Extracts the text and runs it through the
    same LangGraph pipeline as a chat message would.
    """
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    safe_name = f"{uuid.uuid4().hex}_{file.filename}"
    file_path = os.path.join(settings.UPLOAD_DIR, safe_name)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    extracted_text = extract_text_from_pdf(file_path)
    if not extracted_text:
        raise HTTPException(
            status_code=422,
            detail="Could not extract any text from this PDF. Try a text-based PDF, not a scanned image.",
        )

    try:
        result = _run_graph(extracted_text, {}, {})
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI processing failed: {str(e)}")

    return ChatResponse(
        reply=result.get("reply", ""),
        complaint_data=ComplaintFields(**result.get("complaint_data", {})),
        risk_assessment=RiskAssessment(**result.get("risk_assessment", {})),
    )


@router.post("/complaints", response_model=ComplaintRecordOut)
def save_complaint(payload: SaveComplaintRequest, db: Session = Depends(get_db)):
    """'Commit to QMS Ledger' - persists the reviewed complaint to the database."""
    complaint = Complaint(
        **payload.complaint_data.model_dump(),
        **payload.risk_assessment.model_dump(),
        pdf_name=payload.pdf_name,
    )
    db.add(complaint)
    db.commit()
    db.refresh(complaint)
    return complaint


@router.get("/complaints", response_model=list[ComplaintRecordOut])
def list_complaints(db: Session = Depends(get_db)):
    return db.query(Complaint).order_by(Complaint.created_at.desc()).all()


@router.get("/complaints/{complaint_id}", response_model=ComplaintRecordOut)
def get_complaint(complaint_id: int, db: Session = Depends(get_db)):
    complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
    return complaint


@router.delete("/complaints/{complaint_id}")
def delete_complaint(complaint_id: int, db: Session = Depends(get_db)):
    complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
    db.delete(complaint)
    db.commit()
    return {"status": "deleted", "id": complaint_id}
