import aiosqlite

async def init_db():
    async with aiosqlite.connect('database/db.sqlite3') as db:
        await db.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            telegram_id INTEGER UNIQUE,
            balance REAL DEFAULT 0,
            referrer_id INTEGER,
            invited_count INTEGER DEFAULT 0,
            completed_count INTEGER DEFAULT 0
        )''')
        await db.execute('''CREATE TABLE IF NOT EXISTS promos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    code TEXT UNIQUE,
                    bonus_type TEXT,  -- 'instant' or 'deposit_bonus'
                    bonus_value REAL, -- amount for instant, percentage for deposit_bonus (e.g., 0.2 for 20%)
                    max_uses INTEGER,
                    current_uses INTEGER DEFAULT 0
                )''')
        await db.execute('''CREATE TABLE IF NOT EXISTS promo_uses (
                    promo_id INTEGER,
                    user_id INTEGER,
                    PRIMARY KEY (promo_id, user_id)
                )''')
        await db.execute('''CREATE TABLE IF NOT EXISTS active_promos (
                    user_id INTEGER PRIMARY KEY,
                    promo_id INTEGER
                )''')
        await db.commit()

async def create_profile(telegram_id, referrer_id=None):
    async with aiosqlite.connect('database/db.sqlite3') as db:
        cursor = await db.execute('SELECT * FROM users WHERE telegram_id = ?', (telegram_id,))
        row = await cursor.fetchone()
        if row is not None:
            return

        if referrer_id:
            cursor = await db.execute('SELECT telegram_id FROM users WHERE telegram_id = ?', (referrer_id,))
            if not await cursor.fetchone():
                referrer_id = None

        await db.execute("INSERT INTO users (telegram_id, balance, referrer_id) VALUES (?, ?, ?)", (telegram_id, 0, referrer_id))
        await db.commit()

        if referrer_id:
            await db.execute("UPDATE users SET invited_count = invited_count + 1 WHERE telegram_id = ?", (referrer_id,))
            await db.commit()


async def get_referral_stats(telegram_id):
    async with aiosqlite.connect("database/db.sqlite3") as db:
        cursor = await db.execute(
            "SELECT invited_count, completed_count FROM users WHERE telegram_id = ?",
            (telegram_id,)
        )
        row = await cursor.fetchone()
        if row:
            invited = row[0] if row[0] is not None else 0
            completed = row[1] if row[1] is not None else 0
            return invited, completed
        return 0, 0

async def get_profile(telegram_id):
    async with aiosqlite.connect("database/db.sqlite3") as db:
        cursor = await db.execute("SELECT balance FROM users WHERE telegram_id = ?", (telegram_id,))
        return await cursor.fetchone()

async def get_balance(telegram_id):
    async with aiosqlite.connect("database/db.sqlite3") as db:
        await db.execute("INSERT OR IGNORE INTO users (telegram_id, balance) VALUES (?, ?)", (telegram_id, 0))
        await db.commit()
        cursor = await db.execute("SELECT balance FROM users WHERE telegram_id = ?", (telegram_id,))
        bal = await cursor.fetchone()
        if bal is None or bal[0] is None:
            return 0
        return bal[0]

async def update_balance(telegram_id, amount):
    async with aiosqlite.connect("database/db.sqlite3") as db:
        await db.execute("INSERT OR IGNORE INTO users (telegram_id, balance) VALUES (?, ?)", (telegram_id, 0))
        await db.execute("UPDATE users SET balance = balance + ? WHERE telegram_id = ?", (amount, telegram_id))

        cursor = await db.execute("SELECT referrer_id FROM users WHERE telegram_id = ?", (telegram_id,))
        row = await cursor.fetchone()
        if row and row[0]:
            referrer_id = row[0]
            bonus = amount * 0.1
            await db.execute("UPDATE users SET balance = balance + ? WHERE telegram_id = ?", (bonus, referrer_id))
            await db.execute("UPDATE users SET completed_count = completed_count + 1 WHERE telegram_id = ?", (referrer_id,))

        await db.commit()

async def set_balance(telegram_id, amount):
    async with aiosqlite.connect("database/db.sqlite3") as db:
        await db.execute("UPDATE users SET balance = ? WHERE telegram_id = ?", (amount, telegram_id))
        await db.commit()

# Новые функции для промокодов
async def add_promo(code, bonus_type, bonus_value, max_uses):
    async with aiosqlite.connect('database/db.sqlite3') as db:
        await db.execute('INSERT INTO promos (code, bonus_type, bonus_value, max_uses) VALUES (?, ?, ?, ?)', (code, bonus_type, bonus_value, max_uses))
        await db.commit()

async def get_promo(code):
    async with aiosqlite.connect('database/db.sqlite3') as db:
        cursor = await db.execute('SELECT * FROM promos WHERE code = ?', (code,))
        return await cursor.fetchone()

async def check_user_used_promo(promo_id, user_id):
    async with aiosqlite.connect('database/db.sqlite3') as db:
        cursor = await db.execute('SELECT * FROM promo_uses WHERE promo_id = ? AND user_id = ?', (promo_id, user_id))
        return await cursor.fetchone() is not None

async def increment_promo_uses(promo_id):
    async with aiosqlite.connect('database/db.sqlite3') as db:
        await db.execute('UPDATE promos SET current_uses = current_uses + 1 WHERE id = ?', (promo_id,))
        await db.commit()

async def record_promo_use(promo_id, user_id):
    async with aiosqlite.connect('database/db.sqlite3') as db:
        await db.execute('INSERT INTO promo_uses (promo_id, user_id) VALUES (?, ?)', (promo_id, user_id))
        await db.commit()

async def set_active_promo(user_id, promo_id):
    async with aiosqlite.connect('database/db.sqlite3') as db:
        await db.execute('INSERT OR REPLACE INTO active_promos (user_id, promo_id) VALUES (?, ?)', (user_id, promo_id))
        await db.commit()

async def get_active_promo(user_id):
    async with aiosqlite.connect('database/db.sqlite3') as db:
        cursor = await db.execute('SELECT promo_id FROM active_promos WHERE user_id = ?', (user_id,))
        row = await cursor.fetchone()
        if row:
            promo_id = row[0]
            cursor = await db.execute('SELECT * FROM promos WHERE id = ?', (promo_id,))
            return await cursor.fetchone()
        return None

async def clear_active_promo(user_id):
    async with aiosqlite.connect('database/db.sqlite3') as db:
        await db.execute('DELETE FROM active_promos WHERE user_id = ?', (user_id,))
        await db.commit()

async def reset_balance(telegram_id, amount):
    async with aiosqlite.connect("database/db.sqlite3") as db:
        await db.execute("UPDATE users SET balance = ? WHERE telegram_id = ?", (amount, telegram_id))
        await db.commit()
