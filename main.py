import asyncio
from aiogram import Bot, Dispatcher
from handlers import games, payments, payments_admin, withdrawals, referral, promos
from middlewares.old_message import OldMessageMiddleware
from data import init_db
import config

bot = Bot(config.TOKEN)
dp = Dispatcher()

# Регистрируем хендлеры
dp.include_router(games.router)
dp.include_router(payments.router)
dp.include_router(payments_admin.router)
dp.include_router(withdrawals.router)
dp.include_router(referral.router)
dp.include_router(promos.router)

dp.callback_query.middleware(OldMessageMiddleware(hours=48 ))

async def main():
     await init_db()
     await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())