"""phase4 labor tables

Revision ID: 20260225_0003
Revises: 20260225_0002
Create Date: 2026-02-25 00:00:03
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20260225_0003"
down_revision: Union[str, None] = "20260225_0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "labor_employees",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("company_id", sa.String(length=36), nullable=False),
        sa.Column("full_name", sa.String(length=200), nullable=False),
        sa.Column("cost_per_day", sa.Numeric(12, 2), nullable=True),
        sa.Column("cost_per_hour", sa.Numeric(12, 2), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_labor_employees_company_id", "labor_employees", ["company_id"], unique=False)
    op.create_index("ix_labor_employees_full_name", "labor_employees", ["full_name"], unique=False)

    op.create_table(
        "labor_timesheets",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("company_id", sa.String(length=36), nullable=False),
        sa.Column("project_id", sa.String(length=36), nullable=False),
        sa.Column("employee_id", sa.String(length=36), nullable=False),
        sa.Column("work_date", sa.Date(), nullable=False),
        sa.Column("days_worked", sa.Numeric(8, 2), nullable=True),
        sa.Column("hours_worked", sa.Numeric(8, 2), nullable=True),
        sa.Column("cost_amount", sa.Numeric(12, 2), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["employee_id"], ["labor_employees.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_labor_timesheets_company_id", "labor_timesheets", ["company_id"], unique=False)
    op.create_index("ix_labor_timesheets_project_id", "labor_timesheets", ["project_id"], unique=False)
    op.create_index("ix_labor_timesheets_employee_id", "labor_timesheets", ["employee_id"], unique=False)
    op.create_index("ix_labor_timesheets_work_date", "labor_timesheets", ["work_date"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_labor_timesheets_work_date", table_name="labor_timesheets")
    op.drop_index("ix_labor_timesheets_employee_id", table_name="labor_timesheets")
    op.drop_index("ix_labor_timesheets_project_id", table_name="labor_timesheets")
    op.drop_index("ix_labor_timesheets_company_id", table_name="labor_timesheets")
    op.drop_table("labor_timesheets")

    op.drop_index("ix_labor_employees_full_name", table_name="labor_employees")
    op.drop_index("ix_labor_employees_company_id", table_name="labor_employees")
    op.drop_table("labor_employees")
