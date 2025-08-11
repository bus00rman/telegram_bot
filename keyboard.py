from aiogram.utils.keyboard import InlineKeyboardMarkup, InlineKeyboardButton

def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎰 Играть", callback_data="play")],
        [InlineKeyboardButton(text="💰 Пополнить", callback_data="deposit")],
        [InlineKeyboardButton(text="📤 Вывести", callback_data="withdraw")],
        [InlineKeyboardButton(text="🪙 Баланс", callback_data="profile")]
    ])

def game_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎰 Слот", callback_data="slot")],
        [InlineKeyboardButton(text="💣 Кнопочная игра", callback_data="button_game")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="back")]
    ])

def stake_menu(game):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="10⭐️", callback_data=f"{game}_10")],
        [InlineKeyboardButton(text="50⭐️", callback_data=f"{game}_50")],
        [InlineKeyboardButton(text="100⭐️", callback_data=f"{game}_100")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="play")]
    ])
    
def payment_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Назад", callback_data="deposit")]
    ])

def back_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Назад", callback_data="back")]
        ])

def back_withdraw():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Назад", callback_data="withdraw")]
        ])

def back_to_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Назад в меню", callback_data="back")]
        ])

def replay_menu_slot():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔁 Сыграть еще раз", callback_data="slot")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="back")]
    ])

def replay_menu_button():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔁 Сыграть еще раз", callback_data="button_game")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="back")]
    ])

def try_to_pay():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💰 Пополнить", callback_data="deposit")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="play")]
    ])

# def payment_keyboard(amount):
#     return InlineKeyboardMarkup(inline_keyboard=[
#         [InlineKeyboardButton(text=f"Оплатить {amount}⭐️", pay=True)],
#         [InlineKeyboardButton(text="🔙 Назад", callback_data="deposit")]
#     ])