import os
import random
import csv
import io
from datetime import datetime, timedelta
from dotenv import load_dotenv
import psycopg2
from urllib.parse import urlparse

load_dotenv()

CATEGORIES = ["Electronics", "Clothing", "Books", "Home", "Sports",
              "Toys", "Beauty", "Automotive", "Garden", "Food"]
ADJECTIVES = ["Premium", "Budget", "Deluxe", "Basic", "Pro", "Ultra", "Mini", "Max"]
NOUNS = ["Widget", "Gadget", "Device", "Tool", "Kit", "Pack", "Set", "Unit"]

def seed():
    url = urlparse(os.getenv("DATABASE_URL"))
    conn = psycopg2.connect(
        host=url.hostname, database=url.path[1:],
        user=url.username, password=url.password,
        port=url.port, sslmode="require"
    )
    cursor = conn.cursor()

    print("Generating data...")
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    
    now = datetime.utcnow()
    for _ in range(200000):
        name = f"{random.choice(ADJECTIVES)} {random.choice(NOUNS)} {random.randint(1,9999)}"
        category = random.choice(CATEGORIES)
        price = round(random.uniform(5, 500), 2)
        created_at = now - timedelta(seconds=random.randint(0, 10000000))
        writer.writerow([name, category, price, created_at, now])

    buffer.seek(0)
    print("Inserting into database...")
    cursor.copy_expert(
        "COPY products (name, category, price, created_at, updated_at) FROM STDIN WITH CSV",
        buffer
    )
    conn.commit()
    print("Seeding complete!")

seed()