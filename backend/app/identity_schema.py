"""Interactive account metadata, separate from financial and offline credentials."""

import sqlalchemy as sa

from app.models import Base

metadata = Base.metadata
accounts = sa.Table(
    "web_accounts", metadata,
    sa.Column("id", sa.Integer, primary_key=True),
    sa.Column("email", sa.String(254), nullable=False, unique=True),
    sa.Column("password_hash", sa.String(160), nullable=False),
    sa.Column("failed_logins", sa.Integer, nullable=False, server_default="0"),
    sa.Column("retry_after", sa.DateTime(timezone=True)),
)
memberships = sa.Table(
    "web_memberships", metadata,
    sa.Column("account_id", sa.Integer, sa.ForeignKey("web_accounts.id", ondelete="CASCADE"), primary_key=True),
    sa.Column("organization_id", sa.Integer, sa.ForeignKey("organizations.id", ondelete="CASCADE"), primary_key=True),
    sa.Column("role", sa.String(16), nullable=False),
    sa.CheckConstraint("role in ('owner', 'member')", name="ck_web_membership_role"),
)
sessions = sa.Table(
    "web_sessions", metadata,
    sa.Column("digest", sa.String(64), primary_key=True),
    sa.Column("account_id", sa.Integer, sa.ForeignKey("web_accounts.id", ondelete="CASCADE"), nullable=False, index=True),
    sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False, index=True),
)
