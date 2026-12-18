"""Pydantic schemas and validation rules for Grievances AI."""

from __future__ import annotations

import re
from typing import Dict, List, Optional

from pydantic import BaseModel, EmailStr, Field, field_validator


ALLOWED_CATEGORIES = [
    "Electricity Department",
    "Water Department",
    "Roads Department",
    "Sanitation Department",
    "Health Department",
    "Police Department",
    "Other Public Services",
]

ALLOWED_STATUSES = [
    "Submitted",
    "Under Review",
    "In Progress",
    "Resolved",
    "Closed",
]

ALLOWED_URGENCIES = ["Low", "Medium", "High", "Critical"]


class GrievanceCreate(BaseModel):
    citizen_name: str = Field(..., min_length=2, max_length=100, description="Full name of the citizen")
    email: EmailStr = Field(..., description="Valid citizen email address")
    phone: str = Field(..., min_length=7, max_length=20, description="Contact phone number")
    category: str = Field(..., min_length=2, max_length=80, description="Grievance department/category")
    title: str = Field(..., min_length=3, max_length=180, description="Short complaint title")
    description: str = Field(..., min_length=10, max_length=4000, description="Detailed complaint description")
    location: str = Field(..., min_length=2, max_length=200, description="Incident location or ward")

    @field_validator("citizen_name", "category", "title", "description", "location", mode="before")
    @classmethod
    def strip_text(cls, value: str) -> str:
        if isinstance(value, str):
            cleaned = re.sub(r"\s+", " ", value).strip()
            return cleaned
        return value

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        cleaned = value.strip()
        digits = re.sub(r"\D", "", cleaned)
        if len(digits) < 7 or len(digits) > 15:
            raise ValueError("Phone number must contain between 7 and 15 digits.")
        if not re.match(r"^[+\d\s\-()]+$", cleaned):
            raise ValueError("Phone number contains invalid characters.")
        return cleaned

    @field_validator("category")
    @classmethod
    def validate_category(cls, value: str) -> str:
        if value not in ALLOWED_CATEGORIES:
            raise ValueError(f"Category must be one of: {', '.join(ALLOWED_CATEGORIES)}")
        return value


class GrievanceStatusUpdate(BaseModel):
    status: str = Field(..., description="Updated grievance status")
    admin_notes: Optional[str] = Field(default=None, max_length=1000, description="Optional officer remarks")

    @field_validator("status")
    @classmethod
    def validate_status(cls, value: str) -> str:
        cleaned = value.strip()
        if cleaned not in ALLOWED_STATUSES:
            raise ValueError(f"Status must be one of: {', '.join(ALLOWED_STATUSES)}")
        return cleaned


class PredictRequest(BaseModel):
    text: Optional[str] = Field(default=None, max_length=4500, description="Raw complaint text")
    title: Optional[str] = Field(default=None, max_length=180)
    description: Optional[str] = Field(default=None, max_length=4000)
    category: Optional[str] = Field(default=None, max_length=80)

    def combined_text(self) -> str:
        if self.text and self.text.strip():
            return self.text.strip()
        parts = [p.strip() for p in (self.title, self.description) if p and p.strip()]
        return ". ".join(parts)


class PredictResponse(BaseModel):
    urgency: str
    urgency_tier: str
    confidence: Optional[float] = None
    probabilities: Dict[str, float] = Field(default_factory=dict)
    model_loaded: bool
    is_placeholder: bool
    prediction_source: str
    model_name: str
    notice: Optional[str] = None


class GrievanceRecord(BaseModel):
    id: int
    grievance_id: str
    citizen_name: str
    email: str
    phone: str
    category: str
    title: str
    description: str
    location: str
    urgency: str
    urgency_tier: str
    confidence: Optional[float] = None
    probabilities: Dict[str, float] = Field(default_factory=dict)
    prediction_source: str
    status: str
    admin_notes: str
    created_at: str
    updated_at: str


class GrievanceStats(BaseModel):
    total: int
    pending: int
    in_progress: int
    resolved: int
    high_urgency: int
    critical_urgency: int
    by_urgency: Dict[str, int]
    by_status: Dict[str, int]
    by_category: Dict[str, int]


class GrievanceListResponse(BaseModel):
    items: List[GrievanceRecord]
    total: int
    stats: GrievanceStats
