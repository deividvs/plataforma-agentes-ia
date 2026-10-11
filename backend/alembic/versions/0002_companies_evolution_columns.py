"""Add Evolution API columns to companies

Revision ID: 0002
Revises: 0001
Create Date: 2026-09-17
"""

from alembic import op
import sqlalchemy as sa


revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "companies",
        sa.Column("evolution_instance_id", sa.String(length=255), nullable=True),
    )
    op.add_column(
        "companies",
        sa.Column("evolution_api_key", sa.String(length=255), nullable=True),
    )
    op.add_column(
        "companies",
        sa.Column("evolution_api_url", sa.Text(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("companies", "evolution_api_url")
    op.drop_column("companies", "evolution_api_key")
    op.drop_column("companies", "evolution_instance_id")
