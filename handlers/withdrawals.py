from aiogram import Router, types, F
from aiogram.exceptions import TelegramBadRequest
from data import get_balance, set_balance
from keyboard import back_keyboard, back_to_menu
import config

router = Router()

# Словарь для отслеживания пользователей, ожидающих сумму вывода
pending_withdraw = {}
msg_to_delete = {}

@router.callback_query(F.data == "withdraw")
async def withdraw_start(call: types.CallbackQuery):
    telegram_id = call.from_user.id
    pending_withdraw[telegram_id] = True  # помечаем, что ждем сумму от этого пользователя
    await call.message.delete()
    msg = await call.message.answer("Введите сумму Stars⭐️, которую хотите вывести:\n(Минимальная сумма для вывода 50 Stars⭐️)", reply_markup=back_keyboard())
    msg_to_delete[telegram_id] = msg.message_id
    await call.answer()

@router.message(F.text)
async def process_withdraw_amount(message: types.Message):
    telegram_id = message.from_user.id

    # Проверяем, ожидалась ли сумма от этого пользователя
    if not pending_withdraw.get(telegram_id):
        return  # если нет — игнорируем сообщение

    try:
        amount = int(float(message.text))
        if amount <= 49:
            await message.answer("❌ Минимальная сумма вывода 50 Stars⭐️.")
            pending_withdraw.pop(telegram_id, None)
            return

        balance = await get_balance(telegram_id)
        if amount > balance:
            await message.answer(f"❌ У вас недостаточно средств.\n💰 Ваш баланс: {balance} Stars⭐️", reply_markup=back_to_menu())
            pending_withdraw.pop(telegram_id, None)
            return

        # Списываем средства
        await set_balance(telegram_id, balance - amount)

        # Отправляем админу
        admin_msg = (
            "🚨 <b>Заявка на вывод Stars⭐️</b>\n"
            f"👤 Пользователь: @{message.from_user.username or '—'} (<code>{telegram_id}</code>)\n"
            f"💰 Сумма: <b>{amount} Stars⭐️</b>"
        )
        await message.bot.send_message(config.ADMIN_ID, admin_msg, parse_mode="HTML")

        await message.answer("✅ Заявка на вывод отправлена администратору!", reply_markup=back_to_menu())

    except ValueError:
        await message.answer("❌ Введите корректную сумму.")

    finally:
        old_msg_id = msg_to_delete.get(telegram_id, None)
        if isinstance(old_msg_id, int):
            try:
                await message.bot.delete_message(chat_id=message.chat.id, message_id=old_msg_id)
            except TelegramBadRequest:
                pass

        try:
            await message.delete()
        except TelegramBadRequest:
            pass

        # Очищаем статус
        pending_withdraw.pop(telegram_id, None)