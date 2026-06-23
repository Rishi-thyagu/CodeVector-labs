import os
import base64
import json
from fastapi import FastAPI, Query
from sqlalchemy import text
from database import engine

app = FastAPI(title="CodeVector Product Catalog")

@app.get("/")
def root():
    return {"message": "API is running"}

@app.get("/products")
def get_products(
    category: str = Query(None),
    limit: int = Query(20, le=100),
    cursor: str = Query(None)
):
    # Decode cursor if provided
    if cursor:
        decoded = json.loads(base64.b64decode(cursor))
        last_created_at = decoded["created_at"]
        last_id = decoded["id"]
    
    with engine.connect() as conn:
        if cursor:
            if category:
                query = text("""
                    SELECT id, name, category, price, created_at
                    FROM products
                    WHERE category = :category
                    AND (created_at, id) < (:last_created_at, :last_id)
                    ORDER BY created_at DESC, id DESC
                    LIMIT :limit
                """)
                rows = conn.execute(query, {
                    "category": category,
                    "last_created_at": last_created_at,
                    "last_id": last_id,
                    "limit": limit
                }).fetchall()
            else:
                query = text("""
                    SELECT id, name, category, price, created_at
                    FROM products
                    WHERE (created_at, id) < (:last_created_at, :last_id)
                    ORDER BY created_at DESC, id DESC
                    LIMIT :limit
                """)
                rows = conn.execute(query, {
                    "last_created_at": last_created_at,
                    "last_id": last_id,
                    "limit": limit
                }).fetchall()
        else:
            if category:
                query = text("""
                    SELECT id, name, category, price, created_at
                    FROM products
                    WHERE category = :category
                    ORDER BY created_at DESC, id DESC
                    LIMIT :limit
                """)
                rows = conn.execute(query, {
                    "category": category,
                    "limit": limit
                }).fetchall()
            else:
                query = text("""
                    SELECT id, name, category, price, created_at
                    FROM products
                    ORDER BY created_at DESC, id DESC
                    LIMIT :limit
                """)
                rows = conn.execute(query, {
                    "limit": limit
                }).fetchall()

    # Build response
    products = []
    for row in rows:
        products.append({
            "id": row.id,
            "name": row.name,
            "category": row.category,
            "price": row.price,
            "created_at": str(row.created_at)
        })

    # Build next cursor from last product
    next_cursor = None
    if len(rows) == limit:
        last = rows[-1]
        next_cursor = base64.b64encode(json.dumps({
            "created_at": str(last.created_at),
            "id": last.id
        }).encode()).decode()

    return {
        "products": products,
        "next_cursor": next_cursor,
        "count": len(products)
    }