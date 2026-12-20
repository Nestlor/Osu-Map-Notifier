"""add enabled modes to guild settings

Revision ID: 1d69713bac0d
Revises: c3f614cd7aaf
Create Date: 2026-12-20 12:48:40.726418

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '1d69713bac0d'
down_revision: Union[str, Sequence[str], None] = 'c3f614cd7aaf'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "guild_settings",
        sa.Column(
            "enabled_modes",
            sa.String(100),
            nullable=False,
            server_default='["osu", "taiko", "fruits", "mania"]'
        )
    )


def downgrade() -> None:
    op.drop_column("guild_settings", "enabled_modes")