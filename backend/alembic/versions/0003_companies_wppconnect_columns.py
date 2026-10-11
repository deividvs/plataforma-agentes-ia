"""Add legacy wppconnect columns to companies (referenced by whatsapp/connect-waha)

Revision ID: 0003
Revises: 0002
Create Date: 2026-09-17
"""

from alembic import op
import sqlalchemy as sa


revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "companies",
        sa.Column("wppconnect_session_name", sa.String(length=255), nullable=True),
    )
    op.add_column(
        "companies",
        sa.Column("wppconnect_secret_key", sa.String(length=255), nullable=True),
    )
    op.add_column(
        "companies",
        sa.Column("wppconnect_base_url", sa.Text(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("companies", "wppconnect_base_url")
    op.drop_column("companies", "wppconnect_secret_key")
    op.drop_column("companies", "wppconnect_session_name")
