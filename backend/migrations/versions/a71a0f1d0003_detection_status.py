"""Persist the status of committed detection snapshots."""

import sqlalchemy as sa
from alembic import op

revision = "a71a0f1d0003"
down_revision = "a71a0f1d0002"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("detection_runs", sa.Column("status", sa.String(12), nullable=False, server_default="completed"))


def downgrade():
    op.drop_column("detection_runs", "status")
