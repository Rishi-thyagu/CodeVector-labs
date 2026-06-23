import requests
import threading
import psycopg2
from urllib.parse import urlparse
from dotenv import load_dotenv
import os

load_dotenv()

BASE_URL = "http://127.0.0.1:8000"

def insert_new_products():
    url = urlparse(os.getenv("DATABASE_URL"))
    conn = psycopg2.connect(
        host=url.hostname, database=url.path[1:],
        user=url.username, password=url.password,
        port=url.port, sslmode="require"
    )
    cursor = conn.cursor()
    for i in range(50):
        cursor.execute("""
            INSERT INTO products (name, category, price, created_at, updated_at)
            VALUES (%s, %s, %s, NOW(), NOW())
        """, (f"New Arrival {i}", "Electronics", 99.99))
    conn.commit()
    print("50 new products inserted mid-browse")

def browse_products():
    seen_ids = []
    cursor = None
    page = 0

    while True:
        params = {"limit": 100}
        if cursor:
            params["cursor"] = cursor

        response = requests.get(f"{BASE_URL}/products", params=params)
        data = response.json()

        ids = [p["id"] for p in data["products"]]
        seen_ids.extend(ids)

        page += 1

        # Insert new products while browsing page 3
        if page == 3:
            thread = threading.Thread(target=insert_new_products)
            thread.start()

        cursor = data["next_cursor"]
        if not cursor:
            break

    # Check for duplicates
    duplicates = len(seen_ids) - len(set(seen_ids))
    print(f"Total products seen: {len(seen_ids)}")
    print(f"Duplicates found: {duplicates}")

    if duplicates == 0:
        print("✅ PROOF PASSED — zero duplicates, pagination is consistent")
    else:
        print("❌ PROOF FAILED — duplicates detected")

browse_products()