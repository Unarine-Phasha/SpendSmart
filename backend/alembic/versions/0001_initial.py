from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("users", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("email", sa.String(255), nullable=False), sa.Column("full_name", sa.String(120), nullable=False), sa.Column("password_hash", sa.String(255), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False), sa.UniqueConstraint("email"))
    op.create_index("ix_users_email", "users", ["email"])
    op.create_table("categories", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False), sa.Column("name", sa.String(80), nullable=False), sa.Column("type", sa.String(10), nullable=False), sa.Column("is_default", sa.Boolean(), nullable=False, server_default=sa.false()), sa.UniqueConstraint("user_id", "name", "type", name="uq_category_user_name_type"))
    op.create_index("ix_categories_user_id", "categories", ["user_id"])
    op.create_table("transactions", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False), sa.Column("category_id", sa.Integer(), sa.ForeignKey("categories.id", ondelete="RESTRICT"), nullable=False), sa.Column("type", sa.String(10), nullable=False), sa.Column("amount", sa.Numeric(12, 2), nullable=False), sa.Column("date", sa.Date(), nullable=False), sa.Column("description", sa.String(240), nullable=False, server_default=""), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False), sa.CheckConstraint("amount > 0", name="ck_transaction_amount_positive"))
    for col in ("user_id", "category_id", "date"): op.create_index(f"ix_transactions_{col}", "transactions", [col])
    op.create_table("budgets", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False), sa.Column("category_id", sa.Integer(), sa.ForeignKey("categories.id", ondelete="CASCADE"), nullable=False), sa.Column("year", sa.Integer(), nullable=False), sa.Column("month", sa.Integer(), nullable=False), sa.Column("limit_amount", sa.Numeric(12, 2), nullable=False), sa.UniqueConstraint("user_id", "category_id", "year", "month", name="uq_budget_user_category_period"), sa.CheckConstraint("limit_amount > 0", name="ck_budget_limit_positive"), sa.CheckConstraint("month >= 1 AND month <= 12", name="ck_budget_month_range"))
    op.create_index("ix_budgets_user_id", "budgets", ["user_id"])
    op.create_index("ix_budgets_category_id", "budgets", ["category_id"])

def downgrade():
    op.drop_table("budgets")
    op.drop_table("transactions")
    op.drop_table("categories")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
