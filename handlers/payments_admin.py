from aiogram import Router, types
from data import update_balance, clear_active_promo
from keyboard import payment_keyboard, back_keyboard
from aiogram.exceptions import TelegramBadRequest
from handlers.payments import payment_request_messages

router = Router()

@router.callback_query(lambda c: c.data.startswith("confirm_topup"))
async def confirm_topup(call: types.CallbackQuery):
    _, telegram_id, credited = call.data.split(":")
    telegram_id = int(telegram_id)
    credited = int(credited)

    msg_id = payment_request_messages.get(telegram_id)
    if msg_id:
        try:
            await call.bot.delete_message(chat_id=telegram_id, message_id=msg_id)
        except TelegramBadRequest:
            pass
        payment_request_messages.pop(telegram_id, None)

    await update_balance(telegram_id, credited)
    await clear_active_promo(telegram_id)
    await call.bot.send_message(telegram_id, f"✅ Stars зачислены: {credited} Stars 🎉", reply_markup=back_keyboard())
    await call.message.edit_text(f"✅ Пополнение подтверждено и {credited} Stars зачислены.", reply_markup=payment_keyboard())

@router.callback_query(lambda c: c.data.startswith("reject_topup"))
async def reject_topup(call: types.CallbackQuery):
    _, telegram_id = call.data.split(":")
    telegram_id = int(telegram_id)

    msg_id = payment_request_messages.get(telegram_id)
    if msg_id:
        try:
            await call.bot.delete_message(chat_id=telegram_id, message_id=msg_id)
        except TelegramBadRequest:
            pass
        payment_request_messages.pop(telegram_id, None)

    await call.bot.send_message(telegram_id, "❌ Ваше пополнение было отклонено администратором.", reply_markup=payment_keyboard())
    await call.message.edit_text("❌ Пополнение отклонено.", reply_markup=payment_keyboard())