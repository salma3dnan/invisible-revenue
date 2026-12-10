"""Interactive accounts, organization membership and revocable sessions."""

import sqlalchemy as sa
from alembic import op

revision = "f61a0f1d0001"
down_revision = "d41a0f1d0001"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "web_accounts",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("email", sa.String(254), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(160), nullable=False),
        sa.Column("failed_logins", sa.Integer, nullable=False, server_default="0"),
        sa.Column("retry_after", sa.DateTime(timezone=True)),
    )
    op.create_table(
        "web_memberships",
        sa.Column("account_id", sa.Integer, sa.ForeignKey("web_accounts.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("organization_id", sa.Integer, sa.ForeignKey("organizations.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("role", sa.String(16), nullable=False),
        sa.CheckConstraint("role in ('owner', 'member')", name="ck_web_membership_role"),
    )
    op.create_table(
        "web_sessions",
        sa.Column("digest", sa.String(64), primary_key=True),
        sa.Column("account_id", sa.Integer, sa.ForeignKey("web_accounts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_web_sessions_account_id", "web_sessions", ["account_id"])
    op.create_index("ix_web_sessions_expires_at", "web_sessions", ["expires_at"])


def downgrade():
    op.drop_table("web_sessions")
    op.drop_table("web_memberships")
    op.drop_table("web_accounts")
