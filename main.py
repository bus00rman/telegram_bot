import asyncio
from aiogram import Bot, Dispatcher
from handlers import games, payments, payments_admin, withdrawals
#from data import init_db
import config

bot = Bot(config.TOKEN)
dp = Dispatcher()

# Регистрируем хендлеры
dp.include_router(games.router)
dp.include_router(payments.router)
dp.include_router(payments_admin.router)
dp.include_router(withdrawals.router)

async def main():
#     await init_db()
     await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())