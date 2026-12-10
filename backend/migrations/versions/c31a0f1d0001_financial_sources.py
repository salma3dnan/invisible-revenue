"""Phase 3 source relations, descendant of original foundation."""
from alembic import op
from app import phase3_schema
revision = "c31a0f1d0001"
down_revision = "b02151f4a9df"
branch_labels = None
depends_on = None
NAMES = ["customer_registry", "contract_registry", *phase3_schema.SPECS]
def upgrade():
    for name in NAMES:
        phase3_schema.metadata.tables[name].create(op.get_bind())
def downgrade():
    for name in reversed(NAMES):
        phase3_schema.metadata.tables[name].drop(op.get_bind())
