from aiogram import Router, types, F
from aiogram.utils.keyboard import InlineKeyboardBuilder
from keyboard import main_menu, game_menu, stake_menu, replay_menu_slot, back_keyboard, try_to_pay
from data import create_profile, get_profile, get_balance, update_balance
import random

router = Router()

active_games = {}
multipliers_map = {
    1: 1.3,
    2: 1.4,
    5: 1.6,
    7: 1.8,
    10: 2.0,
    15: 3.0
}

@router.message(F.text == "/start")
async def start(msg: types.Message):
    await msg.delete()
    telegram_id = msg.from_user.id
    await create_profile(telegram_id)
    await msg.answer("🎰 Казино Бот\nВыберите действие:", reply_markup=main_menu())

@router.callback_query(F.data == "back")
async def play(call: types.CallbackQuery):

    await call.message.edit_text("🎰 Казино Бот\nВыберите действие:", reply_markup=main_menu())

@router.callback_query(F.data == "play")
async def play(call: types.CallbackQuery):

    await call.message.edit_text("Выберите игру:", reply_markup=game_menu())

@router.callback_query(F.data == "profile")
async def profile(call: types.CallbackQuery):
    await call.message.delete()
    data = await get_profile(call.from_user.id)
    if data:
        balance = data
        await call.message.answer(f"🪙 Баланс: {balance}⭐️", reply_markup=back_keyboard())
    else:
        await call.message.answer("❌ Профиль не найден. Используйте /start.")


# Выбор ставки для слота
@router.callback_query(F.data == "slot")
async def slot_stake(call: types.CallbackQuery):
    await call.message.delete()
    await call.message.answer("Выберите сумму ставки:", reply_markup=stake_menu(game="slot"))

# Игра в слот
@router.callback_query(F.data.startswith("slot_"))
async def slot_game(call: types.CallbackQuery):
    await call.message.delete()
    amount = int(call.data.split("_")[1])
    balance = await get_balance(call.from_user.id)
    if balance < amount:
        await call.message.answer("❌ Недостаточно средств для игры", reply_markup=try_to_pay())
        return

    symbols = ["🍒", "🍋", "7️⃣", "🔔", "🍏", "🍓", "🍑"]
    rows = 3
    columns = 5

    res = []
    all_symbols = []

    for _ in range(rows):
        line = [random.choice(symbols) for _ in range(columns)]
        res.append(" ".join(line))
        all_symbols.extend(line)

    msg = "\n".join(res)

    # Подсчёт количества каждого символа
    symbol_counts = {symbol: all_symbols.count(symbol) for symbol in symbols}

    # Проверки выигрыша
    win = any(count == 15 for count in symbol_counts.values())
    win1 = any(count >= 10 for count in symbol_counts.values())
    win2 = any(count >= 7 for count in symbol_counts.values())
    win3 = any(count >= 5 for count in symbol_counts.values())

    # Проверка на строку с одинаковыми символами
    row_win = any(len(set(line.split())) == 1 for line in res)

    # Отнимаем ставку
    await update_balance(call.from_user.id, -amount)

    # Определяем выигрыш
    if win:
        win_amount = amount * 10
        multiply = "x10"
    elif win1:
        win_amount = amount * 7
        multiply = "x7"
    elif win2 or row_win:
        win_amount = amount * 5
        multiply = "x5"
    elif win3:
        win_amount = amount * 2
        multiply = "x2"
    else:
        win_amount = 0
        multiply = "x0"

    # Вывод результата
    await call.message.answer(msg)

    if win_amount > 0:
        await update_balance(call.from_user.id, win_amount)
        await call.message.answer(f"🎉 Вы выиграли {win_amount}⭐️!\n Множитель {multiply}", reply_markup=replay_menu_slot())
    else:
        await call.message.answer("😢 Не повезло...", reply_markup=replay_menu_slot())


# Запрос ставки для кнопочной игры
@router.callback_query(F.data == "button_game")
async def button_game_stake(call: types.CallbackQuery):
    await call.message.delete()
    await call.message.answer("💰 Выберите ставку:", reply_markup=stake_menu(game="btn"))

# После выбора ставки — выбрать количество ложных
@router.callback_query(F.data.regexp(r"^btn_\d+$"))
async def choose_fake_count(call: types.CallbackQuery):
    await call.message.delete()
    balance = await get_balance(call.from_user.id)
    amount = int(call.data.split("_")[1])

    if balance < amount:
        await call.message.answer("❌ Недостаточно средств для игры.", reply_markup=try_to_pay())
        return
 # Сохраняем сумму ставки во временное хранилище
    active_games[call.from_user.id] = {"stake": amount}

    kb = InlineKeyboardBuilder()
    for count in [1, 2, 5, 7, 10, 15]:
        kb.button(text=f"{count}", callback_data=f"btn_game_{count}")
    kb.button(text="🔙 Назад", callback_data="button_game")
    await call.message.answer("Выберите количество ложных кнопок:", reply_markup=kb.as_markup())

# Старт игры
@router.callback_query(F.data.regexp(r"^btn_game_\d+$"))
async def start_button_game(call: types.CallbackQuery):
    await call.message.delete()
    telegram_id = call.from_user.id
    fake_count = int(call.data.split("_")[2])

    game_data = active_games.get(telegram_id)
    if not game_data or "stake" not in game_data:
        await call.message.answer("Ошибка! Начните сначала.")
        return

    stake = game_data["stake"]
    balance = await get_balance(telegram_id)

    if balance < stake:
        await call.message.answer("❌ Недостаточно средств для ставки.", reply_markup=try_to_pay())
        return

    await update_balance(telegram_id, -stake)

    buttons = ["⬜️"] * 20
    fake_indexes = random.sample(range(20), fake_count)

    active_games[telegram_id] = {
        "buttons": buttons,
        "fake": fake_indexes,
        "clicked": [],
        "stake": stake,
        "multiplier": multipliers_map[fake_count]
    }

    await send_button_grid(call.message, telegram_id, "Игра началась!\nНажимай кнопки, чтобы увеличить выигрыш:")

# Нажатие на кнопку
@router.callback_query(F.data.startswith("click_"))
async def handle_click(call: types.CallbackQuery):
    telegram_id = call.from_user.id
    index = int(call.data.split("_")[1])

    game = active_games.get(telegram_id)
    if not game:
        await call.answer("⛔️ Игра не найдена", show_alert=True)
        return

    if index in game["clicked"]:
        await call.answer("⛔️ Уже нажата")
        return

    game["clicked"].append(index)

    if index in game["fake"]:
        game["buttons"][index] = "🟥"
        await send_button_grid(call.message, telegram_id, "❌ Вы нажали на ложную кнопку. Игра окончена!")
        del active_games[telegram_id]
        return
    else:
        game["buttons"][index] = "🟩"
        await send_button_grid(call.message, telegram_id, "✅ Отлично! Продолжайте или заберите выигрыш.")

# Забрать выигрыш
@router.callback_query(F.data == "take_win")
async def take_win(call: types.CallbackQuery):
    telegram_id = call.from_user.id
    game = active_games.get(telegram_id)

    if not game:
        await call.answer("⛔️ Игра не найдена", show_alert=True)
        return

    win_amount = int(game["stake"] * (1 + len(game["clicked"]) * game["multiplier"]))
    await update_balance(telegram_id, win_amount)

    await call.message.edit_text(f"🎉 Вы забрали {win_amount}⭐️", reply_markup=None)
    del active_games[telegram_id]

# Отображение сетки кнопок
async def send_button_grid(msg: types.Message, telegram_id: int, text: str):
    game = active_games[telegram_id]
    builder = InlineKeyboardBuilder()

    for i in range(20):
        btn = game["buttons"][i]
        if btn == "⬜️":
            builder.button(text=btn, callback_data=f"click_{i}")
        else:
            builder.button(text=btn, callback_data="disabled")

    builder.adjust(5, 5, 5, 5)
    builder.row(types.InlineKeyboardButton(text="💰 Забрать выигрыш", callback_data="take_win"))
    await msg.edit_text(text, reply_markup=builder.as_markup())