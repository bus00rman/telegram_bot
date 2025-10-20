from aiogram import Router, types, F
from aiogram.exceptions import TelegramBadRequest
from data import get_balance, set_balance
from keyboard import back_keyboard, back_to_menu, try_again
import config

router = Router()

pending_withdraw = {}
msg_to_delete = {}

@router.callback_query(F.data == "withdraw")
async def withdraw_start(call: types.CallbackQuery):
    telegram_id = call.from_user.id
    pending_withdraw[telegram_id] = True
    await call.message.delete()
    msg = await call.message.answer("Введите сумму Stars⭐️, которую хотите вывести:\n"
                                    "(Минимальная сумма для вывода 350 Stars⭐️)\n"
                                    "Так же, вывести можно только круглую сумму, кратную 50. Например:\n"
                                    "350, 400, 450, 500 и так далее",
                                    reply_markup=back_keyboard())
    msg_to_delete[telegram_id] = msg.message_id
    await call.answer()

@router.message(F.text, F.from_user.id.func(lambda user_id: pending_withdraw.get(user_id)))
async def process_withdraw_amount(message: types.Message):
    telegram_id = message.from_user.id

    if not pending_withdraw.get(telegram_id):
        return

    try:
        amount = int(float(message.text))
        if amount <= 349:
            await message.answer("❌ Минимальная сумма вывода 350 Stars⭐️.", reply_markup=try_again())
            pending_withdraw.pop(telegram_id, None)
            return

        if amount % 50 != 0:
            await message.answer("❌ Сумма вывода должна быть кратна 50 и не меньше 350", reply_markup=try_again())
            pending_withdraw.pop(telegram_id, None)
            return

        balance = await get_balance(telegram_id)
        if amount > balance:
            await message.answer(f"❌ У вас недостаточно средств.\n💰 Ваш баланс: {balance} Stars⭐️", reply_markup=back_to_menu())
            pending_withdraw.pop(telegram_id, None)
            return

        await set_balance(telegram_id, balance - amount)

        admin_msg = (
            "🚨 <b>Заявка на вывод Stars⭐️</b>\n"
            f"👤 Пользователь: @{message.from_user.username or '—'} (<code>{telegram_id}</code>)\n"
            f"💰 Сумма: <b>{amount} Stars⭐️</b>"
        )
        await message.bot.send_message(config.ADMIN_ID, admin_msg, parse_mode="HTML")

        await message.answer("✅ Заявка на вывод отправлена администратору!", reply_markup=back_to_menu())

    except ValueError:
        await message.answer("❌ Введите корректную сумму.", reply_markup=try_again())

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

        pending_withdraw.pop(telegram_id, None)