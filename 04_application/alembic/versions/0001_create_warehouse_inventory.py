
"""Create warehouse and inventory tables; migrate existing product stock."""

from alembic import op
import sqlalchemy as sa


revision = "0001_warehouse_inventory"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    if not sa.inspect(op.get_bind()).has_table("products"):
        op.create_table(
            "products",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("name", sa.String(100), nullable=False, unique=True),
            sa.Column("price", sa.Float(), nullable=False),
            sa.Column("stock", sa.Integer(), nullable=False),
            sa.Column("category", sa.String(100), nullable=True),
        )
        op.create_index("ix_products_id", "products", ["id"])

    op.create_table(
        "warehouses",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("code", sa.String(40), nullable=False, unique=True),
        sa.Column("address", sa.String(255), nullable=True),
        sa.Column("description", sa.String(500), nullable=True),
        sa.Column("is_active", sa.Integer(), nullable=False, server_default="1"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
        ),
    )

    op.create_table(
        "locations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "warehouse_id",
            sa.Integer(),
            sa.ForeignKey("warehouses.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("code", sa.String(40), nullable=False),
        sa.Column(
            "location_type",
            sa.String(40),
            nullable=False,
            server_default="storage",
        ),
        sa.Column("description", sa.String(500), nullable=True),
        sa.Column("is_active", sa.Integer(), nullable=False, server_default="1"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
        ),
        sa.UniqueConstraint(
            "warehouse_id",
            "code",
            name="uq_location_warehouse_code",
        ),
    )

    op.create_table(
        "inventory",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "product_id",
            sa.Integer(),
            sa.ForeignKey("products.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "location_id",
            sa.Integer(),
            sa.ForeignKey("locations.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("quantity", sa.Integer(), nullable=False, server_default="0"),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
        ),
        sa.UniqueConstraint(
            "product_id",
            "location_id",
            name="uq_inventory_product_location",
        ),
        sa.CheckConstraint(
            "quantity >= 0",
            name="ck_inventory_quantity_nonnegative",
        ),
    )

    op.create_index(
        "ix_inventory_product_id",
        "inventory",
        ["product_id"],
    )
    op.create_index(
        "ix_inventory_location_id",
        "inventory",
        ["location_id"],
    )

    op.create_table(
        "stock_transactions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "product_id",
            sa.Integer(),
            sa.ForeignKey("products.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("transaction_type", sa.String(30), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column(
            "source_location_id",
            sa.Integer(),
            sa.ForeignKey("locations.id", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.Column(
            "destination_location_id",
            sa.Integer(),
            sa.ForeignKey("locations.id", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.Column("reference", sa.String(100), nullable=True),
        sa.Column("note", sa.String(500), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint(
            "quantity > 0",
            name="ck_stock_transaction_quantity_positive",
        ),
    )

    op.create_index(
        "ix_stock_transactions_product_id",
        "stock_transactions",
        ["product_id"],
    )
    op.create_index(
        "ix_stock_transactions_created_at",
        "stock_transactions",
        ["created_at"],
    )

    connection = op.get_bind()

    # Create the initial warehouse and storage location.
    connection.execute(
        sa.text("""
            INSERT INTO warehouses (name, code, description)
            VALUES (
                'انبار مرکزی',
                'MAIN',
                'انبار پیش‌فرض StoreFlow'
            )
        """)
    )

    warehouse_id = connection.execute(
        sa.text("SELECT id FROM warehouses WHERE code = 'MAIN'")
    ).scalar_one()

    connection.execute(
        sa.text("""
            INSERT INTO locations (
                warehouse_id, name, code, location_type, description
            )
            VALUES (
                :warehouse_id,
                'ناحیه A',
                'A-01',
                'storage',
                'محل پیش‌فرض نگهداری کالا'
            )
        """),
        {"warehouse_id": warehouse_id},
    )

    location_id = connection.execute(
        sa.text("""
            SELECT id FROM locations
            WHERE warehouse_id = :warehouse_id AND code = 'A-01'
        """),
        {"warehouse_id": warehouse_id},
    ).scalar_one()

    # Copy existing product stock into inventory.
    connection.execute(
        sa.text("""
            INSERT INTO inventory (product_id, location_id, quantity)
            SELECT id, :location_id, stock
            FROM products
            WHERE stock > 0
        """),
        {"location_id": location_id},
    )

    # Record the migrated quantities as opening balances.
    connection.execute(
        sa.text("""
            INSERT INTO stock_transactions (
                product_id,
                transaction_type,
                quantity,
                destination_location_id,
                reference,
                note
            )
            SELECT
                id,
                'opening_balance',
                stock,
                :location_id,
                'INITIAL-MIGRATION',
                'انتقال موجودی اولیه از جدول محصولات'
            FROM products
            WHERE stock > 0
        """),
        {"location_id": location_id},
    )


def downgrade():
    op.drop_index(
        "ix_stock_transactions_created_at",
        table_name="stock_transactions",
    )
    op.drop_index(
        "ix_stock_transactions_product_id",
        table_name="stock_transactions",
    )
    op.drop_table("stock_transactions")

    op.drop_index("ix_inventory_location_id", table_name="inventory")
    op.drop_index("ix_inventory_product_id", table_name="inventory")
    op.drop_table("inventory")

    op.drop_table("locations")
    op.drop_table("warehouses")
