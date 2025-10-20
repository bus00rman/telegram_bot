from aiogram import Router, types, F
from aiogram.exceptions import TelegramBadRequest
from keyboard import back_keyboard, back_to_menu, pay_promo, promo_again
from data import (add_promo, get_promo, check_user_used_promo, increment_promo_uses,
                  record_promo_use, set_active_promo, update_balance)
import config  # Для ADMIN_ID

router = Router()

pending_promos = {}
msg_to_delete = {}

@router.callback_query(F.data == "promos")
async def enter_promo(call: types.CallbackQuery):
    msg = await call.message.edit_text("🎟 Функция уникальных промокодов\n\n"
                                       "Получить промокоды можешь в официальном канале бота: https://t.me/BalckOne_official\n"
                                       "Промокоды ограничены, достанется на всем, будь первым!\n"
                                       "Успей забрать свой!!!\n\n"
                                       "Введите промокод:", reply_markup=back_keyboard())
    telegram_id = call.from_user.id
    pending_promos[telegram_id] = True
    msg_to_delete[call.from_user.id] = msg.message_id
    await call.answer()

@router.message(F.text, F.from_user.id.func(lambda user_id: pending_promos.get(user_id)))
async def receive_promo(message: types.Message):
    telegram_id = message.from_user.id
    if not pending_promos.get(telegram_id):
        return

    code = message.text.strip().upper()  # Предполагаем, что коды в верхнем регистре
    promo = await get_promo(code)

    try:
        await message.delete()
    except TelegramBadRequest:
        pass

    old_msg_id = msg_to_delete.get(telegram_id)
    if old_msg_id:
        try:
            await message.bot.delete_message(chat_id=message.chat.id, message_id=old_msg_id)
        except TelegramBadRequest:
            pass
        msg_to_delete.pop(telegram_id, None)

    if not promo:
        await message.answer("❌ Неверный промокод.", reply_markup=promo_again())
        pending_promos.pop(telegram_id, None)
        return

    promo_id, _, bonus_type, bonus_value, max_uses, current_uses = promo
    if current_uses >= max_uses:
        await message.answer("❌ Промокод исчерпан.", reply_markup=back_to_menu())
        pending_promos.pop(telegram_id, None)
        return

    if await check_user_used_promo(promo_id, telegram_id):
        await message.answer("❌ Вы уже использовали этот промокод.", reply_markup=back_to_menu())
        pending_promos.pop(telegram_id, None)
        return

    await increment_promo_uses(promo_id)
    await record_promo_use(promo_id, telegram_id)

    if bonus_type == 'instant':
        await update_balance(telegram_id, bonus_value)
        await message.answer(f"✅ Добавлено {bonus_value} ⭐️ на баланс!", reply_markup=back_to_menu())
    elif bonus_type == 'deposit_bonus':
        await set_active_promo(telegram_id, promo_id)
        await message.answer("✅ Промокод активирован! Теперь пополните баланс для получения бонуса.", reply_markup=pay_promo())

@router.message(F.text.startswith("/add_promo"), F.from_user.id == config.ADMIN_ID)
async def add_promo_cmd(message: types.Message):
    parts = message.text.split()
    await message.delete()
    if len(parts) != 5:
        await message.answer("Использование: /add_promo code type value max_uses\n"
                             "type: instant или deposit_bonus\n"
                             "value: сумма (для instant) или процент (0.2 для 20% в deposit_bonus)")
        return
    code, bonus_type, value, max_uses = parts[1], parts[2], float(parts[3]), int(parts[4])
    if bonus_type not in ['instant', 'deposit_bonus']:
        await message.answer("❌ Неверный type.")
        return
    await add_promo(code.upper(), bonus_type, value, max_uses)
    await message.answer(f"✅ Промокод добавлен! {code}")