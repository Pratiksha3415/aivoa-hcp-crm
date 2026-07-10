import uuid
import datetime as dt

from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship

from app.database import Base


def gen_id():
    return str(uuid.uuid4())


class HCP(Base):
    """A Healthcare Professional (doctor) that a field rep interacts with."""
    __tablename__ = "hcps"

    id = Column(String(36), primary_key=True, default=gen_id)
    name = Column(String(120), nullable=False)
    specialty = Column(String(120))
    hospital = Column(String(200))
    phone = Column(String(30))
    email = Column(String(120))
    created_at = Column(DateTime, default=dt.datetime.utcnow)

    interactions = relationship("Interaction", back_populates="hcp", cascade="all, delete-orphan")


class Interaction(Base):
    """A logged interaction between a rep and an HCP."""
    __tablename__ = "interactions"

    id = Column(String(36), primary_key=True, default=gen_id)
    hcp_id = Column(String(36), ForeignKey("hcps.id"), nullable=False)

    rep_name = Column(String(120), default="Field Rep")
    channel = Column(String(30), default="visit")  # visit | call | email | virtual
    interaction_date = Column(DateTime, default=dt.datetime.utcnow)

    topics_discussed = Column(Text)          # comma-separated or free text
    samples_given = Column(Text)              # free text list
    sentiment = Column(String(20))            # positive | neutral | negative
    notes = Column(Text)                      # raw notes / transcript

    follow_up_date = Column(DateTime, nullable=True)
    follow_up_notes = Column(Text, nullable=True)

    compliance_flag = Column(Boolean, default=False)
    compliance_reason = Column(Text, nullable=True)

    source = Column(String(20), default="form")  # "form" or "chat"

    created_at = Column(DateTime, default=dt.datetime.utcnow)
    updated_at = Column(DateTime, default=dt.datetime.utcnow, onupdate=dt.datetime.utcnow)

    hcp = relationship("HCP", back_populates="interactions")
