from aiogram import Router, types, F

from data import get_referral_stats
from keyboard import back_to_menu

router = Router()


@router.callback_query(F.data == "referral")
async def invite_friend(call: types.CallbackQuery):
    telegram_id = call.from_user.id
    await call.message.delete()
    invited, completed = await get_referral_stats(telegram_id)
    referral_link = f"t.me/{(await call.bot.get_me()).username}?start={telegram_id}"

    await call.message.answer(
        "📩 Реферальная программа\n\n"
        "Правила:\n"
        "- Пригласите друга по вашей уникальной ссылке.\n"
        "- Когда друг пополнит баланс, вы получите 10% от суммы пополнения.\n\n"
        f"Вы пригласили: {invited} друзей\n"
        f"Из них выполнили задание: {completed}\n\n"
        f"Ваша реферальная ссылка: {referral_link}\n"
        "Скопируйте ссылку и отправьте друзьям!",
        reply_markup=back_to_menu()
    )