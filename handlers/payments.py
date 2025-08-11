from aiogram import Router, types, F
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.exceptions import TelegramBadRequest
from keyboard import payment_keyboard, back_keyboard
import config

router = Router()

pending_payments = {}
msg_to_delete = {}
payment_request_messages ={}

@router.callback_query(F.data == "deposit")
async def deposit(call: types.CallbackQuery):
    telegram_id = call.from_user.id
    pending_payments[telegram_id] = True
    await call.message.delete()
    msg = await call.message.answer("💳 Введите сумму Rub, которую хотите пополнить:\nМинимальная сумма для пополнения 50₽\nБаланс в Stars. 1⭐️=2₽", reply_markup=back_keyboard())
    msg_to_delete[call.from_user.id] = msg.message_id
    await call.answer()

@router.message(F.text)
async def receive_payment_amount(message: types.Message):
    telegram_id = message.from_user.id

    if not pending_payments.get(telegram_id):
        return

    try:
        amount = int(float(message.text))
        if amount < 50:
            await message.answer("❌ Минимальная сумма пополнения — 50₽.", reply_markup=payment_keyboard())
            pending_payments.pop(telegram_id, None)
            return

        # Считаем, сколько зачислим с учётом комиссии
        credited = int(amount * 0.5)  # округление вниз

        # Отправляем данные админу
        kb = InlineKeyboardBuilder()
        kb.button(text=f"✅ Зачислить {credited}", callback_data=f"confirm_topup:{telegram_id}:{credited}")
        kb.button(text="❌ Отклонить", callback_data=f"reject_topup:{telegram_id}")
        kb.adjust(1)

        await message.bot.send_message(
            config.ADMIN_ID,
            f"📥 <b>Пополнение Stars</b>\n"
            f"👤 Пользователь: @{message.from_user.username or '—'} (<code>{telegram_id}</code>)\n"
            f"💳 Перевёл: {amount} Stars\n"
            f"💰 К зачислению: {credited} Stars\n\n"
            f"👉 Проверь перевод на карту вручную.",
            reply_markup=kb.as_markup(),
            parse_mode="HTML"
        )

        msg1 = await message.answer(
            "✅ Отправьте перевод на карту администратора:\n\n"
            f"<code>{config.ADMIN_CARD}</code>\n\n"
            "После перевода администратор подтвердит и Stars будут зачислены."
        )
        payment_request_messages[telegram_id] = msg1.message_id

    except ValueError:
        await message.answer("❌ Введите корректную сумму.", reply_markup=payment_keyboard())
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

        pending_payments.pop(telegram_id, None)