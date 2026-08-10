import aiosqlite
import json

DB_NAME = "marketplace.db"

async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY, city TEXT)
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, username TEXT, 
                phone TEXT, city TEXT, description TEXT, price TEXT, photos TEXT
            )
        """)
        await db.commit()

async def get_user_city(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute("SELECT city FROM users WHERE user_id = ?", (user_id,)) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else None

async def set_user_city(user_id, city):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            INSERT INTO users (user_id, city) VALUES (?, ?)
            ON CONFLICT(user_id) DO UPDATE SET city = excluded.city
        """, (user_id, city))
        await db.commit()

async def add_item(user_id, username, phone, city, description, price, photos_list):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            INSERT INTO items (user_id, username, phone, city, description, price, photos)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (user_id, username, phone, city, description, price, json.dumps(photos_list)))
        await db.commit()

async def get_items_by_city(city):
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute("SELECT id, user_id, username, phone, description, price, photos FROM items WHERE city = ?", (city,)) as cursor:
            rows = await cursor.fetchall()
            items = []
            for r in rows:
                items.append({
                    "id": r[0],
                    "user_id": r[1],
                    "username": r[2],
                    "phone": r[3],
                    "description": r[4],
                    "price": r[5],
                    "photos": json.loads(r[6])
                })
            return items

async def get_user_items(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute("SELECT id, city, description, price, photos, username, phone FROM items WHERE user_id = ?", (user_id,)) as cursor:
            rows = await cursor.fetchall()
            items = []
            for r in rows:
                items.append({
                    "id": r[0],
                    "city": r[1],
                    "description": r[2],
                    "price": r[3],
                    "photos": json.loads(r[4]),
                    "username": r[5],
                    "phone": r[6]
                })
            return items

async def delete_item(item_id):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("DELETE FROM items WHERE id = ?", (item_id,))
        await db.commit()
