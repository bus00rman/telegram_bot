from datetime import datetime, timezone
from aiogram import BaseMiddleware
from aiogram.types import CallbackQuery
from aiogram.exceptions import TelegramBadRequest

class OldMessageMiddleware(BaseMiddleware):
    def __init__(self, hours: int = 48):
        super().__init__()
        self.hours = hours

    def is_too_old(self, message):
        if not message.date:
            return False
        now = datetime.now(timezone.utc)
        return (now - message.date).total_seconds() > self.hours * 3600

    async def __call__(self, handler, event: CallbackQuery, data: dict):
        if self.is_too_old(event.message):
            try:
                await event.message.edit_text("⛔ Сообщение устарело")
            except TelegramBadRequest:
                pass
            from keyboard import main_menu  # путь под свой проект
            await event.message.answer("♠️ Главное меню BlackOne ♠️\n\n"
                     "Скорее начинай играть и выигрывай!\n"
                     "Так же подписывайся на официальный канал бота: https://t.me/BalckOne_official\n"
                     "Ведь только там ты сможешь одним из первых получить уникальный промокод и узнать все новости!\n"
                     "Приглашай друзей и получай бонусы, принимай участие в различных акциях!\n"
                     "Удачной игры и хорошего отдыха! Помни, удача всегда с тобой.\n\n"
                     "Выберите действие:", reply_markup=main_menu())
            return
        return await handler(event, data)