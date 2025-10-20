from aiogram.utils.keyboard import InlineKeyboardMarkup, InlineKeyboardButton

def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎰 Играть", callback_data="play")],
        [InlineKeyboardButton(text="💰 Пополнить", callback_data="deposit")],
        [InlineKeyboardButton(text="📤 Вывести", callback_data="oops")],  #withdraw
        [InlineKeyboardButton(text="🪙 Баланс", callback_data="profile")],
        [InlineKeyboardButton(text="👤 Пригласить друга", callback_data="referral")],
        [InlineKeyboardButton(text="🎟 Ввести промокод", callback_data="promos")]
    ])

def game_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🍓 Слоты", callback_data="slot")],
        [InlineKeyboardButton(text="💣 Mines", callback_data="button_game")],
        #[InlineKeyboardButton(text="🎰 Рулетка подарков", callback_data="roulette")],
        [InlineKeyboardButton(text="♠️ BlackJack", callback_data="blackjack")],
        [InlineKeyboardButton(text="🚀 Rocket", callback_data="rocket")],
        [InlineKeyboardButton(text="A♥️ Покер", callback_data="poker")],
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

def promo_again():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎟 Ввести еще раз", callback_data="promos")],
        [InlineKeyboardButton(text="🔙 Назад в меню", callback_data="back")]
        ])

def pay_promo():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💰 Пополнить", callback_data="deposit")],
        [InlineKeyboardButton(text="🔙 В меню", callback_data="back")]
    ])

def replay_menu_slot():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔁 Сыграть еще раз", callback_data="slot")],
        [InlineKeyboardButton(text="🔙 Назад в меню", callback_data="back")]
    ])

def replay_menu_button():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔁 Сыграть еще раз", callback_data="button_game")],
        [InlineKeyboardButton(text="🔙 Назад в меню", callback_data="back")]
    ])

def replay_menu_roulette():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔁 Сыграть еще раз", callback_data="roulette")],
        [InlineKeyboardButton(text="🔙 Назад в меню", callback_data="back")]
    ])

def replay_menu_blackjack():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔁 Сыграть еще раз", callback_data="blackjack")],
        [InlineKeyboardButton(text="🔙 Назад в меню", callback_data="back")]
    ])

def replay_menu_rocket():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔁 Сыграть еще раз", callback_data="rocket")],
        [InlineKeyboardButton(text="🔙 Назад в меню", callback_data="back")]
    ])

def replay_menu_poker():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔁 Сыграть еще раз", callback_data="poker")],
        [InlineKeyboardButton(text="🔙 Назад в меню", callback_data="back")]
    ])

def roulette_game_stake(game):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📎 Standard", callback_data=f"{game}_standard")],
        [InlineKeyboardButton(text="❇️ Plus", callback_data=f"{game}_plus")],
        [InlineKeyboardButton(text="💠 EXTREME", callback_data=f"{game}_extreme")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="play")]
    ])

def chances_keyboard(mode):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Крутить рулетку", callback_data=f"spin_{mode}")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="roulette")]
    ])

def get_gift(prize, mode):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎁 Забрать подарок", callback_data=f"take_{mode}_{prize['name']}")],
        [InlineKeyboardButton(text="📲 Перевести на баланс", callback_data=f"convert_{mode}_{prize['name']}")]
    ])

def tack_or_ckip():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🃏 Взять карту", callback_data=f"blackjack_hit")],
        [InlineKeyboardButton(text="🛑 Остановиться", callback_data=f"blackjack_stand")]
    ])

def stop_button(game_id):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🛑 Остановить", callback_data=f"stop_rocket_{game_id}")]
    ])

def poker_action_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Пасс", callback_data="poker_continue")],
        [InlineKeyboardButton(text="Повысить 2х", callback_data="poker_raise_2")],
        [InlineKeyboardButton(text="Повысить 3х", callback_data="poker_raise_3")],
        [InlineKeyboardButton(text="Повысить 5х", callback_data="poker_raise_5")],
        [InlineKeyboardButton(text="All-in", callback_data="poker_allin")]
    ])

def try_to_pay():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💰 Пополнить", callback_data="deposit")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="play")]
    ])

def try_again():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Попробовать снова", callback_data="withdraw")]
    ])

# def payment_keyboard(amount):
#     return InlineKeyboardMarkup(inline_keyboard=[
#         [InlineKeyboardButton(text=f"Оплатить {amount}⭐️", pay=True)],
#         [InlineKeyboardButton(text="🔙 Назад", callback_data="deposit")]
#     ])