from datetime import datetime, timezone, timedelta
from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update, delete
from app.database.models import (
    User,
    UserPreference,
    Conversation,
    Message,
    IntegrationConnection,
    PendingAction,
    ActivityHistory,
    generate_uuid,
    utc_now,
)
from app.core.security import encrypt_token, decrypt_token


class UserRepository:
    @staticmethod
    async def get_or_create_default_user(db: AsyncSession) -> User:
        """Retrieves or creates the default elder profile for demo/local use."""
        result = await db.execute(select(User).limit(1))
        user = result.scalars().first()
        if not user:
            user = User(
                id=generate_uuid(),
                elder_name="Meera",
                phone_number="+91 98712 34560",
                preferred_language="hi",
            )
            db.add(user)
            await db.flush()

            pref = UserPreference(
                id=generate_uuid(),
                user_id=user.id,
                primary_caregiver_name="Ananya Sharma",
                primary_caregiver_phone="+91 98712 34560",
                home_address="Home (B-42 Green Park)",
                hospital_address="Max Super Speciality Hospital",
                pharmacy_name="Apollo Pharmacy Green Park",
            )
            db.add(pref)
            await db.commit()
            await db.refresh(user)
        return user

    @staticmethod
    async def get_user_by_id(db: AsyncSession, user_id: str) -> Optional[User]:
        result = await db.execute(select(User).where(User.id == user_id))
        return result.scalars().first()


class ConversationRepository:
    @staticmethod
    async def get_or_create_conversation(
        db: AsyncSession, user_id: str, conversation_id: Optional[str] = None, language: str = "hi"
    ) -> Conversation:
        if conversation_id:
            result = await db.execute(select(Conversation).where(Conversation.id == conversation_id, Conversation.user_id == user_id))
            conv = result.scalars().first()
            if conv:
                return conv

        conv = Conversation(
            id=generate_uuid(),
            user_id=user_id,
            title="Daily Assistant Chat",
            language=language,
        )
        db.add(conv)
        await db.flush()
        return conv

    @staticmethod
    async def add_message(
        db: AsyncSession, conversation_id: str, sender: str, content: str, language: str = "hi", intent: Optional[str] = None
    ) -> Message:
        msg = Message(
            id=generate_uuid(),
            conversation_id=conversation_id,
            sender=sender,
            content=content,
            language=language,
            intent=intent,
        )
        db.add(msg)
        await db.flush()
        return msg

    @staticmethod
    async def get_conversation_messages(db: AsyncSession, conversation_id: str, limit: int = 20) -> List[Message]:
        result = await db.execute(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.desc())
            .limit(limit)
        )
        messages = list(result.scalars().all())
        messages.reverse()
        return messages


class PendingActionRepository:
    @staticmethod
    async def create_action(
        db: AsyncSession,
        user_id: str,
        conversation_id: Optional[str],
        action_type: str,
        summary: str,
        spoken_summary: Optional[str],
        payload: Dict[str, Any],
        expires_minutes: int = 15,
        idempotency_key: Optional[str] = None,
    ) -> PendingAction:
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes)
        action = PendingAction(
            id=generate_uuid(),
            user_id=user_id,
            conversation_id=conversation_id,
            action_type=action_type,
            summary=summary,
            spoken_summary=spoken_summary,
            payload=payload,
            status="awaiting_confirmation",
            idempotency_key=idempotency_key,
            expires_at=expires_at,
        )
        db.add(action)
        await db.flush()
        return action

    @staticmethod
    async def get_action_by_id(db: AsyncSession, action_id: str) -> Optional[PendingAction]:
        result = await db.execute(select(PendingAction).where(PendingAction.id == action_id))
        return result.scalars().first()

    @staticmethod
    async def get_pending_actions(db: AsyncSession, user_id: str) -> List[PendingAction]:
        now = datetime.now(timezone.utc)
        result = await db.execute(
            select(PendingAction).where(
                PendingAction.user_id == user_id,
                PendingAction.status == "awaiting_confirmation",
                PendingAction.expires_at > now,
            )
        )
        return list(result.scalars().all())

    @staticmethod
    async def update_status(db: AsyncSession, action_id: str, status: str) -> Optional[PendingAction]:
        action = await PendingActionRepository.get_action_by_id(db, action_id)
        if action:
            action.status = status
            await db.flush()
        return action


class ActivityRepository:
    @staticmethod
    async def log_activity(
        db: AsyncSession,
        user_id: str,
        title: str,
        subtitle: str,
        category: str,
        status: str,
        icon: str = "check-circle",
        details: Optional[Dict[str, Any]] = None,
    ) -> ActivityHistory:
        act = ActivityHistory(
            id=generate_uuid(),
            user_id=user_id,
            title=title,
            subtitle=subtitle,
            category=category,
            status=status,
            icon=icon,
            details=details or {},
        )
        db.add(act)
        await db.flush()
        return act

    @staticmethod
    async def get_activities(db: AsyncSession, user_id: str, limit: int = 50) -> List[ActivityHistory]:
        result = await db.execute(
            select(ActivityHistory)
            .where(ActivityHistory.user_id == user_id)
            .order_by(ActivityHistory.created_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())


class IntegrationRepository:
    @staticmethod
    async def get_connection(db: AsyncSession, user_id: str, provider: str) -> Optional[IntegrationConnection]:
        result = await db.execute(
            select(IntegrationConnection).where(
                IntegrationConnection.user_id == user_id,
                IntegrationConnection.provider == provider,
            )
        )
        return result.scalars().first()

    @staticmethod
    async def save_connection(
        db: AsyncSession,
        user_id: str,
        provider: str,
        access_token: Optional[str] = None,
        refresh_token: Optional[str] = None,
        expires_at: Optional[datetime] = None,
        status: str = "connected",
    ) -> IntegrationConnection:
        conn = await IntegrationRepository.get_connection(db, user_id, provider)
        if not conn:
            conn = IntegrationConnection(
                id=generate_uuid(),
                user_id=user_id,
                provider=provider,
            )
            db.add(conn)

        conn.status = status
        if access_token:
            conn.encrypted_access_token = encrypt_token(access_token)
        if refresh_token:
            conn.encrypted_refresh_token = encrypt_token(refresh_token)
        if expires_at:
            conn.expires_at = expires_at

        await db.flush()
        return conn

    @staticmethod
    async def get_decrypted_token(conn: Optional[IntegrationConnection]) -> Optional[str]:
        if not conn or not conn.encrypted_access_token:
            return None
        return decrypt_token(conn.encrypted_access_token)
