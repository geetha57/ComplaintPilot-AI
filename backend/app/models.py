"""
SQLAlchemy ORM models.
"""
from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func

from app.database import Base


class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(Integer, primary_key=True, index=True)

    # --- Complaint form fields ---
    customer_name = Column(String(255), nullable=True)
    product_name = Column(String(255), nullable=True)
    strength = Column(String(100), nullable=True)
    batch_number = Column(String(100), nullable=True)
    manufacturing_date = Column(String(50), nullable=True)
    expiry_date = Column(String(50), nullable=True)
    affected_quantity = Column(String(100), nullable=True)
    complaint_category = Column(String(255), nullable=True)
    complaint_description = Column(Text, nullable=True)

    # --- AI risk assessment fields ---
    severity = Column(String(50), nullable=True)
    priority = Column(String(50), nullable=True)
    possible_root_cause = Column(Text, nullable=True)
    next_action = Column(String(255), nullable=True)
    summary = Column(Text, nullable=True)

    # --- Metadata ---
    pdf_name = Column(String(255), nullable=True)
    status = Column(String(50), default="Open")  # Open, Investigating, CAPA Implemented, Closed

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
