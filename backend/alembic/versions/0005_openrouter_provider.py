"""Allow OpenRouter credentials next to OpenAI ones.

Revision ID: 0005
Revises: 0004
"""

from typing import Sequence, Union

from alembic import op


revision: str = "0005"
down_revision: Union[str, None] = "0004"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

CONSTRAINT = "chk_ai_provider_credentials_provider"
TABLE = "ai_provider_credentials"


def upgrade() -> None:
    op.drop_constraint(CONSTRAINT, TABLE, type_="check")
    op.create_check_constraint(
        CONSTRAINT,
        TABLE,
        "provider IN ('openai', 'openrouter')",
    )


def downgrade() -> None:
    op.execute(f"DELETE FROM {TABLE} WHERE provider = 'openrouter'")
    op.drop_constraint(CONSTRAINT, TABLE, type_="check")
    op.create_check_constraint(CONSTRAINT, TABLE, "provider = 'openai'")
