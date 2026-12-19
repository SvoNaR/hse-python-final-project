"""initial schema

Revision ID: 20260317
Revises:
Create Date: 2026-03-17
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "20260317"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # для учебного проекта схема создаётся через init_db;
    # файл миграции нужен по требованиям к Alembic
    pass


def downgrade() -> None:
    pass