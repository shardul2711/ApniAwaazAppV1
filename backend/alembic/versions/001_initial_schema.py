"""Initial database schema migration

Revision ID: 001_initial_schema
Revises: 
Create Date: 2026-11-30 18:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '001_initial_schema'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Users table
    op.create_table(
        'users',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('elder_name', sa.String(100), nullable=False, server_default='Elder'),
        sa.Column('phone_number', sa.String(20), nullable=False, unique=True),
        sa.Column('preferred_language', sa.String(10), nullable=False, server_default='hi'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
    )

    # User preferences table
    op.create_table(
        'user_preferences',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, unique=True),
        sa.Column('text_scale', sa.String(20), server_default='standard'),
        sa.Column('speech_speed', sa.String(20), server_default='normal'),
        sa.Column('high_contrast', sa.Boolean, server_default=sa.false()),
        sa.Column('voice_assist_active', sa.Boolean, server_default=sa.true()),
        sa.Column('primary_caregiver_name', sa.String(100), server_default='Ananya Sharma'),
        sa.Column('primary_caregiver_phone', sa.String(20), server_default='+91 98712 34560'),
        sa.Column('home_address', sa.String(255), server_default='Home (B-42 Green Park)'),
        sa.Column('hospital_address', sa.String(255), server_default='Max Super Speciality Hospital'),
        sa.Column('pharmacy_name', sa.String(255), server_default='Apollo Pharmacy Green Park'),
        sa.Column('enabled_capabilities', sa.JSON, nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
    )

    # Conversations table
    op.create_table(
        'conversations',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('title', sa.String(200), server_default='Daily Conversation'),
        sa.Column('language', sa.String(10), server_default='hi'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
    )

    # Messages table
    op.create_table(
        'messages',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('conversation_id', sa.String(36), sa.ForeignKey('conversations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('sender', sa.String(20), nullable=False),
        sa.Column('content', sa.Text, nullable=False),
        sa.Column('language', sa.String(10), server_default='hi'),
        sa.Column('intent', sa.String(50), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=True),
    )

    # Integration connections table
    op.create_table(
        'integration_connections',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('provider', sa.String(50), nullable=False),
        sa.Column('status', sa.String(30), server_default='disconnected'),
        sa.Column('encrypted_access_token', sa.Text, nullable=True),
        sa.Column('encrypted_refresh_token', sa.Text, nullable=True),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint('user_id', 'provider', name='uq_user_provider'),
    )

    # Pending actions table
    op.create_table(
        'pending_actions',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('conversation_id', sa.String(36), sa.ForeignKey('conversations.id', ondelete='SET NULL'), nullable=True),
        sa.Column('action_type', sa.String(50), nullable=False),
        sa.Column('summary', sa.String(255), nullable=False),
        sa.Column('spoken_summary', sa.String(500), nullable=True),
        sa.Column('payload', sa.JSON, nullable=False),
        sa.Column('status', sa.String(30), server_default='awaiting_confirmation'),
        sa.Column('idempotency_key', sa.String(100), unique=True, nullable=True),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=True),
    )

    # Activity history table
    op.create_table(
        'activity_history',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('title', sa.String(200), nullable=False),
        sa.Column('subtitle', sa.String(255), nullable=False),
        sa.Column('category', sa.String(50), nullable=False),
        sa.Column('status', sa.String(30), nullable=False),
        sa.Column('icon', sa.String(50), server_default='check-circle'),
        sa.Column('details', sa.JSON, nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=True),
    )


def downgrade() -> None:
    op.drop_table('activity_history')
    op.drop_table('pending_actions')
    op.drop_table('integration_connections')
    op.drop_table('messages')
    op.drop_table('conversations')
    op.drop_table('user_preferences')
    op.drop_table('users')
