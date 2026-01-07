# alembic/versions/20260107_01_create_tenants.py
"""create tenants table"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "20260107_01"
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table(
        "tenants",
        sa.Column("domain", sa.Text(), primary_key=True),
        sa.Column("client_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("theme_config", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("brand_name", sa.Text(), nullable=True),
        sa.Column("active", sa.Boolean(), server_default=sa.sql.expression.true(), nullable=False),
        sa.Column("script_in_head", sa.Text(), nullable=True),
        sa.Column("script_in_body", sa.Text(), nullable=True),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.TIMESTAMP(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now(), nullable=False),
    )
    op.create_index("ix_tenants_active", "tenants", ["active"])

def downgrade():
    op.drop_index("ix_tenants_active", table_name="tenants")
    op.drop_table("tenants")
