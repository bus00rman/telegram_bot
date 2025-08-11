import aiosqlite

async def create_profile(telegram_id):
    async with aiosqlite.connect('database/db.sqlite3') as db:
        await db.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            telegram_id INTEGER UNIQUE,
            balance REAL DEFAULT 0
        )''')
        cursor = await db.execute('SELECT * FROM users WHERE telegram_id = ?', (telegram_id,))
        row = await cursor.fetchone()
        if row is not None:
            return
        await db.execute("INSERT INTO users (telegram_id, balance) VALUES (?, ?)", (telegram_id, 0))
        await db.commit()

async def get_profile(telegram_id):
    async with aiosqlite.connect("database/db.sqlite3") as db:
        cursor = await db.execute("SELECT balance FROM users WHERE telegram_id = ?", (telegram_id,))
        return await cursor.fetchone()

async def get_balance(telegram_id):
    async with aiosqlite.connect("database/db.sqlite3") as db:
        await db.execute("INSERT OR IGNORE INTO users (telegram_id) VALUES (?)", (telegram_id,))
        await db.commit()
        cursor = await db.execute("SELECT balance FROM users WHERE telegram_id = ?", (telegram_id,))
        bal = await cursor.fetchone()
        return bal[0]

async def update_balance(telegram_id, amount):
    async with aiosqlite.connect("database/db.sqlite3") as db:
        await db.execute("INSERT OR IGNORE INTO users (telegram_id) VALUES (?)", (telegram_id,))
        await db.execute("UPDATE users SET balance = balance + ? WHERE telegram_id = ?", (amount, telegram_id))
        await db.commit()

async def set_balance(telegram_id, amount):
    async with aiosqlite.connect("database/db.sqlite3") as db:
        await db.execute("UPDATE users SET balance = ? WHERE telegram_id = ?", (amount, telegram_id))
        await db.commit()