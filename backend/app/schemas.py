import datetime as dt
from typing import Optional
from pydantic import BaseModel, ConfigDict


class HCPCreate(BaseModel):
    name: str
    specialty: Optional[str] = None
    hospital: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None


class HCPOut(HCPCreate):
    model_config = ConfigDict(from_attributes=True)
    id: str


class InteractionCreate(BaseModel):
    hcp_id: str
    rep_name: Optional[str] = "Field Rep"
    channel: Optional[str] = "visit"
    interaction_date: Optional[dt.datetime] = None
    topics_discussed: Optional[str] = None
    samples_given: Optional[str] = None
    sentiment: Optional[str] = None
    notes: Optional[str] = None
    follow_up_date: Optional[dt.datetime] = None
    follow_up_notes: Optional[str] = None
    source: Optional[str] = "form"


class InteractionUpdate(BaseModel):
    channel: Optional[str] = None
    topics_discussed: Optional[str] = None
    samples_given: Optional[str] = None
    sentiment: Optional[str] = None
    notes: Optional[str] = None
    follow_up_date: Optional[dt.datetime] = None
    follow_up_notes: Optional[str] = None


class InteractionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    hcp_id: str
    rep_name: str
    channel: str
    interaction_date: dt.datetime
    topics_discussed: Optional[str] = None
    samples_given: Optional[str] = None
    sentiment: Optional[str] = None
    notes: Optional[str] = None
    follow_up_date: Optional[dt.datetime] = None
    follow_up_notes: Optional[str] = None
    compliance_flag: bool
    compliance_reason: Optional[str] = None
    source: str
    created_at: dt.datetime
    updated_at: dt.datetime


class ChatMessage(BaseModel):
    session_id: Optional[str] = "default"
    message: str
    hcp_id: Optional[str] = None  # optional context: which HCP this chat concerns


class ChatResponse(BaseModel):
    reply: str
    tool_calls: list[str] = []
    interaction: Optional[InteractionOut] = None
