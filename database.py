import aiosqlite


DB = "market.db"


async def create_db():

    async with aiosqlite.connect(DB) as db:

        await db.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY,
            name TEXT,
            username TEXT,
            referrals INTEGER DEFAULT 0
        )
        """)


        await db.execute("""
        CREATE TABLE IF NOT EXISTS ads(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            photo TEXT,
            title TEXT,
            price TEXT,
            location TEXT,
            phone TEXT
        )
        """)


        await db.commit()