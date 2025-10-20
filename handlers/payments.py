from aiogram import Router, types, F
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.exceptions import TelegramBadRequest
from keyboard import payment_keyboard, back_keyboard
from data import get_active_promo
import config

router = Router()

pending_payments = {}
msg_to_delete = {}
payment_request_messages = {}

@router.callback_query(F.data == "deposit")
async def deposit(call: types.CallbackQuery):
    telegram_id = call.from_user.id
    pending_payments[telegram_id] = True
    await call.message.delete()
    msg = await call.message.answer("💳 Введите сумму Rub, которую хотите пополнить:\n"
                                    "Минимальная сумма для пополнения 50₽\n"
                                    "Баланс в Stars.\n\n"
                                    "При пополнении, стоимость делится:\n"
                                    "от 50 ₽ до 499 ₽ - на 2\n"
                                    "от 500 ₽ до 999 ₽ - на 1.9\n"
                                    "от 1000 ₽ до 3000 ₽ - на 1.8\n"
                                    "больше 3000 ₽ - на 1.7\n", reply_markup=back_keyboard())
    msg_to_delete[call.from_user.id] = msg.message_id
    await call.answer()

# @router.message()
# async def debug_message(message: types.Message):
#     await message.answer(f"Получено сообщение: {message.text}")

@router.message(F.text, F.from_user.id.func(lambda user_id: pending_payments.get(user_id)))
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

        if 50 <= amount < 499:
            credited = int(amount * 0.5)
        elif 500 <= amount < 999:
            credited = int(amount * 0.526315789)
        elif 1000 <= amount < 3000:
            credited = int(amount * 0.5555555555555556)
        else:
            credited = int(amount * 0.588235294)

        # Проверяем активный промокод и применяем бонус
        bonus_text = ""
        active_promo = await get_active_promo(telegram_id)
        if active_promo and active_promo[2] == 'deposit_bonus':  # bonus_type
            bonus = int(credited * active_promo[3])  # bonus_value как процент
            credited += bonus
            bonus_text = f"\nБонус от промо: +{bonus} ⭐️ ( {int(active_promo[3]*100)}% )"

        kb = InlineKeyboardBuilder()
        kb.button(text=f"✅ Зачислить {credited}", callback_data=f"confirm_topup:{telegram_id}:{credited}")
        kb.button(text="❌ Отклонить", callback_data=f"reject_topup:{telegram_id}")
        kb.adjust(1)

        await message.bot.send_message(
            config.ADMIN_ID,
            f"📥 <b>Пополнение Stars</b>\n"
            f"👤 Пользователь: @{message.from_user.username or '—'} (<code>{telegram_id}</code>)\n"
            f"💳 Перевёл: {amount}\n"
            f"💰 К зачислению: {credited} Stars{bonus_text}\n\n"
            f"👉 Проверь перевод на карту вручную.",
            reply_markup=kb.as_markup(),
            parse_mode="HTML"
        )

        msg1 = await message.answer(
            "✅ Отправьте перевод на карту администратора:\n\n"
            f"{config.ADMIN_CARD}\n\n"
            "После перевода администратор подтвердит и Stars будут зачислены.\n"
            "Важное примечание! Отправлять сумму строго "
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