from database import engine
from sqlalchemy import text

with engine.connect() as conn:
    conn.execute(text("""
        CREATE INDEX IF NOT EXISTS idx_products_cursor 
        ON products (created_at DESC, id DESC)
    """))
    conn.execute(text("""
        CREATE INDEX IF NOT EXISTS idx_products_category_cursor 
        ON products (category, created_at DESC, id DESC)
    """))
    conn.commit()
    print("Indexes created successfully")