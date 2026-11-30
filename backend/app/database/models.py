from datetime import datetime, timezone
import uuid
from typing import Any, Dict, List, Optional
from sqlalchemy import (
    Column,
    String,
    Text,
    DateTime,
    Boolean,
    ForeignKey,
    JSON,
    Integer,
    UniqueConstraint,
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


def generate_uuid() -> str:
    return str(uuid.uuid4())


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    elder_name = Column(String(100), nullable=False, default="Elder")
    phone_number = Column(String(20), unique=True, index=True, nullable=False)
    preferred_language = Column(String(10), nullable=False, default="hi")  # hi, mr, en
    created_at = Column(DateTime(timezone=True), default=utc_now)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)

    preferences = relationship("UserPreference", back_populates="user", uselist=False, cascade="all, delete-orphan")
    conversations = relationship("Conversation", back_populates="user", cascade="all, delete-orphan")
    integrations = relationship("IntegrationConnection", back_populates="user", cascade="all, delete-orphan")
    pending_actions = relationship("PendingAction", back_populates="user", cascade="all, delete-orphan")
    activities = relationship("ActivityHistory", back_populates="user", cascade="all, delete-orphan")


class UserPreference(Base):
    __tablename__ = "user_preferences"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True)
    text_scale = Column(String(20), default="standard")  # standard, large, xlarge
    speech_speed = Column(String(20), default="normal")  # slow, normal, fast
    high_contrast = Column(Boolean, default=False)
    voice_assist_active = Column(Boolean, default=True)

    primary_caregiver_name = Column(String(100), default="Ananya Sharma")
    primary_caregiver_phone = Column(String(20), default="+91 98712 34560")
    home_address = Column(String(255), default="Home (B-42 Green Park)")
    hospital_address = Column(String(255), default="Max Super Speciality Hospital")
    pharmacy_name = Column(String(255), default="Apollo Pharmacy Green Park")

    enabled_capabilities = Column(
        JSON,
        default=lambda: {
            "rideBooking": True,
            "groceryOrdering": True,
            "medicineRefill": True,
            "contactSaving": True,
            "familyCalling": True,
        },
    )

    created_at = Column(DateTime(timezone=True), default=utc_now)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)

    user = relationship("User", back_populates="preferences")


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), default="Daily Conversation")
    language = Column(String(10), default="hi")
    created_at = Column(DateTime(timezone=True), default=utc_now)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)

    user = relationship("User", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation", order_by="Message.created_at", cascade="all, delete-orphan")
    pending_actions = relationship("PendingAction", back_populates="conversation", cascade="all, delete-orphan")


class Message(Base):
    __tablename__ = "messages"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    conversation_id = Column(String(36), ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False, index=True)
    sender = Column(String(20), nullable=False)  # user, assistant
    content = Column(Text, nullable=False)
    language = Column(String(10), default="hi")
    intent = Column(String(50), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now)

    conversation = relationship("Conversation", back_populates="messages")


class IntegrationConnection(Base):
    __tablename__ = "integration_connections"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    provider = Column(String(50), nullable=False)  # instamart, uber, namma_yatri
    status = Column(String(30), default="disconnected")  # connected, disconnected, expired
    encrypted_access_token = Column(Text, nullable=True)
    encrypted_refresh_token = Column(Text, nullable=True)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)

    __table_args__ = (UniqueConstraint("user_id", "provider", name="uq_user_provider"),)

    user = relationship("User", back_populates="integrations")


class PendingAction(Base):
    __tablename__ = "pending_actions"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    conversation_id = Column(String(36), ForeignKey("conversations.id", ondelete="SET NULL"), nullable=True)
    action_type = Column(String(50), nullable=False)  # grocery_checkout, book_ride, initiate_call, etc.
    summary = Column(String(255), nullable=False)
    spoken_summary = Column(String(500), nullable=True)
    payload = Column(JSON, nullable=False, default=dict)
    status = Column(String(30), default="awaiting_confirmation")  # awaiting_confirmation, confirmed, rejected, expired, executed
    idempotency_key = Column(String(100), unique=True, index=True, nullable=True)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now)

    user = relationship("User", back_populates="pending_actions")
    conversation = relationship("Conversation", back_populates="pending_actions")


class ActivityHistory(Base):
    __tablename__ = "activity_history"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    subtitle = Column(String(255), nullable=False)
    category = Column(String(50), nullable=False)  # ride, medicine, grocery, call, reminder
    status = Column(String(30), nullable=False)  # draft, awaiting_confirmation, submitting, succeeded, failed, cancelled
    icon = Column(String(50), default="check-circle")
    details = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now)

    user = relationship("User", back_populates="activities")
