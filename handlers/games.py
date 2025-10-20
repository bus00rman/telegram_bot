from aiogram import Router, types, F
from aiogram.types import FSInputFile
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.exceptions import TelegramBadRequest
from itertools import combinations

from keyboard import (main_menu, game_menu, stake_menu, replay_menu_slot,
                      replay_menu_button, back_keyboard, try_to_pay,
                      roulette_game_stake, chances_keyboard, get_gift,
                      replay_menu_roulette, tack_or_ckip, replay_menu_blackjack,
                      stop_button, replay_menu_rocket, poker_action_menu, replay_menu_poker)
from data import create_profile, get_profile, get_balance, update_balance, reset_balance
from config import ADMIN_ID
from random import choices
import random
import asyncio

router = Router()

active_games = {}
multipliers_map = {
    1: 0.01,
    2: 0.07,
    5: 0.25,
    7: 0.75,
    10: 2.0,
    15: 5.0
}

@router.message(F.text.startswith("/start"))
async def start(msg: types.Message):
    await msg.delete()
    telegram_id = msg.from_user.id
    referrer_id = None
    if msg.text.startswith("/start ") and len(msg.text.split()) > 1:
        try:
            referrer_id = int(msg.text.split()[1])
            print(f"Received referrer_id: {referrer_id} for telegram_id: {telegram_id}")
        except ValueError:
            print(f"Invalid referrer_id in /start: {msg.text}")
            referrer_id = None
    await create_profile(telegram_id, referrer_id)
    await msg.answer(".")
    await msg.answer("♠️ Добро пожаловать в BlackOne ♠️\n\n"
                     "Устал от рутины и хочешь отдохнуть? - BlackOne для тебя!\n"
                     "Самый лучший, самый развивающийся игровой бот!\n"
                     "Скорее начинай играть и выигрывай!\n"
                     "Так же подписывайся на официальный канал бота: https://t.me/BalckOne_official\n"
                     "Ведь только там ты сможешь одним из первых получить уникальный промокод и узнать все новости!\n"
                     "Приглашай друзей и получай бонусы, принимай участие в различных акциях!\n"
                     "Удачной игры и хорошего отдыха! Помни, удача всегда с тобой.\n\n"
                     "Выберите действие:", reply_markup=main_menu())

@router.callback_query(F.data == "back")
async def play(call: types.CallbackQuery):
    await call.message.edit_text("♠️ Главное меню BlackOne ♠️\n\n"
                     "Скорее начинай играть и выигрывай!\n"
                     "Так же подписывайся на официальный канал бота: https://t.me/BalckOne_official\n"
                     "Ведь только там ты сможешь одним из первых получить уникальный промокод и узнать все новости!\n"
                     "Приглашай друзей и получай бонусы, принимай участие в различных акциях!\n"
                     "Удачной игры и хорошего отдыха! Помни, удача всегда с тобой.\n\n"
                     "Выберите действие:", reply_markup=main_menu())

#set balance
@router.message(F.text.startswith("/set_balance"), F.from_user.id == ADMIN_ID)
async def set_balance(msg: types.Message):
    await msg.delete()
    try:
        _, telegram_id_str, amount_str = msg.text.split()
        telegram_id = int(telegram_id_str)
        amount = float(amount_str)  # Или int, если баланс целочисленный
    except ValueError:
        await msg.answer("❌ Некорректный формат. Используйте: /set_balance <telegram_id> <amount>")
        return

    await reset_balance(telegram_id, amount)
    await msg.answer(f"✅ Баланс пользователя {telegram_id} установлен на {amount}⭐️")

#withdrawals come soon
@router.callback_query(F.data == "oops")
async def oops(call: types.CallbackQuery):
    await call.answer("⏱️ Скоро будет", show_alert=True)

@router.callback_query(F.data == "play")
async def play(call: types.CallbackQuery):
    await call.message.edit_text("♠️ BlackOne ♠️\n\n"
                                 "Выберите игру:", reply_markup=game_menu())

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
    await call.message.answer("Слоты 🍓\n"
                              "Выбирайте ставку и выигрывайте!\n\n"
                              "Выигрышные комбинации:\n"
                              "5 Одинаковых = 2х\n"
                              "7 Одинаковых = 5х\n"
                              "Целый ряд = 5х\n"
                              "10 Одинаковых = 15х\n"
                              "15 Одинаковых = 50х\n\n"
                              "Выберите сумму ставки:", reply_markup=stake_menu(game="slot"))

# Функция для генерации текста сетки
def generate_grid_text(grid):
    return "\n".join(" ".join(row) for row in grid)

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

    # res = []
    # all_symbols = []

    # Генерируем финальную сетку
    final_grid = [[random.choice(symbols) for _ in range(columns)] for _ in range(rows)]
    all_symbols = [symbol for row in final_grid for symbol in row]

    # for _ in range(rows):
    #     line = [random.choice(symbols) for _ in range(columns)]
    #     res.append(" ".join(line))
    #     all_symbols.extend(line)
    #
    # msg = "\n".join(res)

    # Подсчёт количества каждого символа
    symbol_counts = {symbol: all_symbols.count(symbol) for symbol in symbols}

    # Проверки выигрыша
    win = any(count == 15 for count in symbol_counts.values())
    win1 = any(count >= 10 for count in symbol_counts.values())
    win2 = any(count >= 7 for count in symbol_counts.values())
    win3 = any(count >= 5 for count in symbol_counts.values())

    row_win = any(len(set(row)) == 1 for row in final_grid)
    # Проверка на строку с одинаковыми символами
#    row_win = any(len(set(line.split())) == 1 for line in res)

    # Отнимаем ставку
    await update_balance(call.from_user.id, -amount)

    # Определяем выигрыш
    if win:
        win_amount = amount * 50
        multiply = "x50"
    elif win1:
        win_amount = amount * 15
        multiply = "x15"
    elif win2 or row_win:
        win_amount = amount * 5
        multiply = "x5"
    elif win3:
        win_amount = amount * 2
        multiply = "x2"
    else:
        win_amount = 0
        multiply = "x0"

    # Начинаем анимацию
    # Инициализируем текущую сетку случайными символами
    current_grid = [[random.choice(symbols) for _ in range(columns)] for _ in range(rows)]
    fruit_msg = await call.message.answer(generate_grid_text(current_grid))

    locked_columns = set()
    spins_per_column = 5  # Количество спинов перед фиксацией следующего столбца

    try:
        for col_to_lock in range(columns):
            for _ in range(spins_per_column):
                # Копируем финальную сетку для фиксированных столбцов
                current_grid = [
                    [final_grid[r][c] if c in locked_columns else random.choice(symbols) for c in range(columns)]
                    for r in range(rows)]
                await fruit_msg.edit_text(generate_grid_text(current_grid))
                await asyncio.sleep(0.09)  # Скорость анимации, можно регулировать

            # Фиксируем текущий столбец
            locked_columns.add(col_to_lock)

        # Финальная фиксация (на случай, если последний спин не обновил)
        await fruit_msg.edit_text(generate_grid_text(final_grid))
    except TelegramBadRequest:
        # Обработка ошибок редактирования (например, если сообщение удалено)
        pass

    # Вывод результата
#    fruit_msg = await call.message.answer(msg)

    # Ждём 5 секунд и удаляем сообщение с фруктами
    asyncio.create_task(delete_after_delay(fruit_msg, 5))

    if win_amount > 0:
        await update_balance(call.from_user.id, win_amount)
        await call.message.answer(
            f"🎉 Вы выиграли {win_amount}⭐️!\n Множитель {multiply}",
            reply_markup=replay_menu_slot()
        )
    else:
        await call.message.answer("😢 Не повезло...", reply_markup=replay_menu_slot())

    # Функция для удаления с задержкой
async def delete_after_delay(message: types.Message, delay: int):
    await asyncio.sleep(delay)
    try:
        await message.delete()
    except TelegramBadRequest:
        pass

# Запрос ставки для кнопочной игры
@router.callback_query(F.data == "button_game")
async def button_game_stake(call: types.CallbackQuery):
    await call.message.delete()
    await call.message.answer("Mines 💣\n\n"
                              "💰 Выберите ставку:", reply_markup=stake_menu(game="btn"))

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
    await call.message.answer("Множитель за каждую кнопку:\n"
                              "1 = 0.01х\n"
                              "2 = 0.07х\n"
                              "5 = 0.25х\n"
                              "7 = 0.75х\n"
                              "10 = 2х\n"
                              "15 = 5х\n\n"
                              "Выберите количество ложных кнопок:", reply_markup=kb.as_markup())

# Старт игры
@router.callback_query(F.data.regexp(r"^btn_game_\d+$"))
async def start_button_game(call: types.CallbackQuery):
   # await call.message.delete()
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
        await call.answer("⛔️ Уже нажата", show_alert=True)
        return

    game["clicked"].append(index)

    if index in game["fake"]:
        game["buttons"][index] = "🟥"
        await send_button_grid(call.message, telegram_id, "❌ Вы нажали на ложную кнопку. Игра окончена!")
        del active_games[telegram_id]
        # Ждём 3 секунды
        await asyncio.sleep(3)
        # Меняем текст и кнопки на "сыграть ещё раз"
        await call.message.edit_text(
            "😢 Вы проиграли!\nХотите сыграть ещё раз?",
            reply_markup=replay_menu_button()
        )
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

    await call.message.edit_text(f"🎉 Вы забрали {win_amount}⭐️", reply_markup=replay_menu_button())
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

# игра Рулетка с подарками
PRIZES = {
    "standard": [
        {"name": "💝 Сердце", "value": "15⭐️", "weight": 21.371, "image": "media_dir/hart_gift.jpg"},
        {"name": "🧸 Мишка", "value": "15⭐️", "weight": 21.371, "image": "media_dir/bear_gift.jpg"},
        {"name": "🎁 Подарок", "value": "25⭐️", "weight": 25, "image": "media_dir/box_gift.jpg"},
        {"name": "🌹 Роза", "value": "25⭐️", "weight": 25, "image": "media_dir/rous_gift.jpg"},
        {"name": "🎂 Тортик", "value": "50⭐️", "weight": 1.21, "image": "media_dir/cake_gift.jpg"},
        {"name": "💐 Букет", "value": "50⭐️", "weight": 1.21, "image": "media_dir/flowers_gift.jpg"},
        {"name": "🚀 Ракета", "value": "50⭐️", "weight": 1.21, "image": "media_dir/rocket_gift.jpg"},
        {"name": "🏆 Кубок", "value": "100⭐️", "weight": 0.806, "image": "media_dir/cup_gift.jpg"},
        {"name": "💍 Кольцо", "value": "100⭐️", "weight": 0.806, "image": "media_dir/ring_gift.jpg"},
        {"name": "💎 Алмаз", "value": "100⭐️", "weight": 0.806, "image": "media_dir/dimond_gift.jpg"},
        {"name": "🍾 Шампанское", "value": "50⭐️", "weight": 1.21, "image": "media_dir/champagne_gift.jpg"}
    ],
    "plus": [
        {"name": "💝 Сердце", "value": "15⭐️", "weight": 6.98, "image": "media_dir/hart_gift.jpg"},
        {"name": "🧸 Мишка", "value": "15⭐️", "weight": 6.98, "image": "media_dir/bear_gift.jpg"},
        {"name": "🎁 Подарок", "value": "25⭐️", "weight": 11.61, "image": "media_dir/box_gift.jpg"},
        {"name": "🌹 Роза", "value": "25⭐️", "weight": 11.61, "image": "media_dir/rous_gift.jpg"},
        {"name": "🎂 Тортик", "value": "50⭐️", "weight": 11.61, "image": "media_dir/cake_gift.jpg"},
        {"name": "💐 Букет", "value": "50⭐️", "weight": 11.61, "image": "media_dir/flowers_gift.jpg"},
        {"name": "🚀 Ракета", "value": "50⭐️", "weight": 11.61, "image": "media_dir/rocket_gift.jpg"},
        {"name": "🏆 Кубок", "value": "100⭐️", "weight": 5.46, "image": "media_dir/cup_gift.jpg"},
        {"name": "💍 Кольцо", "value": "100⭐️", "weight": 5.46, "image": "media_dir/ring_gift.jpg"},
        {"name": "💎 Алмаз", "value": "100⭐️", "weight": 5.46, "image": "media_dir/dimond_gift.jpg"},
        {"name": "🍾 Шампанское", "value": "50⭐️", "weight": 11.61, "image": "media_dir/champagne_gift.jpg"}
    ],
    "extreme": [
        {"name": "💝 Сердце", "value": "15⭐️", "weight": 0.806, "image": "media_dir/hart_gift.jpg"},
        {"name": "🧸 Мишка", "value": "15⭐️", "weight": 0.806, "image": "media_dir/bear_gift.jpg"},
        {"name": "🎁 Подарок", "value": "25⭐️", "weight": 1.21, "image": "media_dir/box_gift.jpg"},
        {"name": "🌹 Роза", "value": "25⭐️", "weight": 11.61, "image": "media_dir/rous_gift.jpg"},
        {"name": "🎂 Тортик", "value": "50⭐️", "weight": 21.37, "image": "media_dir/cake_gift.jpg"},
        {"name": "💐 Букет", "value": "50⭐️", "weight": 21.37, "image": "media_dir/flowers_gift.jpg"},
        {"name": "🚀 Ракета", "value": "50⭐️", "weight": 21.37, "image": "media_dir/rocket_gift.jpg"},
        {"name": "🏆 Кубок", "value": "100⭐️", "weight": 25, "image": "media_dir/cup_gift.jpg"},
        {"name": "💍 Кольцо", "value": "100⭐️", "weight": 25, "image": "media_dir/ring_gift.jpg"},
        {"name": "💎 Алмаз", "value": "100⭐️", "weight": 25, "image": "media_dir/dimond_gift.jpg"},
        {"name": "🍾 Шампанское", "value": "50⭐️", "weight": 21.37, "image": "media_dir/champagne_gift.jpg"},
        {"name": "💠🧢 Кепка Дурова💠", "value": "200000⭐️", "weight": 0.001, "image": "media_dir/durovs_cap_gift.jpg"}
    ],
}

@router.callback_query(F.data == "roulette")
async def roulette_choose_game (call: types.CallbackQuery):
    await call.message.delete()
    await call.message.answer(
        "Добро пожаловать в игру (Рулетка подарков)\n"
        "Выберите режим игры, от него будет зависеть ваш выигрыш:\n\n"
        "1. Игра Standard за 25⭐️\n"
        "2. Игра Plus за 50⭐️\n"
        "3. Игра EXTREME за 1000⭐️ (для особо удачливых)",
        reply_markup=roulette_game_stake(game="rol")
    )

@router.callback_query(F.data.startswith("rol_"))
async def roulette_game(call: types.CallbackQuery):
    await call.message.delete()
    mode = call.data.split("_")[1]
    #amount = {"standard": 25, "plus": 50, "extreme": 1000}.get(mode, 25)
    #balance = await get_balance(call.from_user.id)
    #if balance < amount:
    #    await call.message.answer("❌ Недостаточно средств для игры", reply_markup=try_to_pay())
    #    return

    prizes = PRIZES.get(mode, PRIZES["standard"])
    #total_weight = sum(p["weight"] for p in prizes)
    chances_text = f"🎰 Шансы на призы в режиме {mode.capitalize()}:\n\n"
    for prize in prizes:
        chance = (prize["weight"]) #/ total_weight) * 200
        chance_text = f"{chance:.3f}".rstrip('0').rstrip('.')
        chances_text += f"• {prize['name']}: {chance_text}%\n"

    await call.message.answer(
        chances_text,
        reply_markup=chances_keyboard(mode)
    )

@router.callback_query(F.data.startswith("spin_"))
async def roulette_spin(call: types.CallbackQuery):
    await call.message.delete()
    mode = call.data.split("_")[1]
    amount = {"standard": 25, "plus": 50, "extreme": 1000}.get(mode, 25)

    balance = await get_balance(call.from_user.id)
    if balance < amount:
        await call.message.answer("❌ Недостаточно средств для игры", reply_markup=try_to_pay())
        return

    prizes = PRIZES.get(mode, PRIZES["standard"])
    prize = choices(
        [p["value"] for p in prizes],
        weights=[p["weight"] for p in prizes],
        k=1
    )[0]
    selected_prize = next(p for p in prizes if p["value"] == prize)

    await update_balance(call.from_user.id, -amount)

    video_path = "media_dir/roulette.MOV"
    video = FSInputFile(video_path)

    sent_message = await call.message.answer_video(
        video=video,
        caption="🔄 Рулетка крутится... Подождите результаты!",
        supports_streaming=True
    )

    await asyncio.sleep(7.5)
    await call.bot.delete_message(
        chat_id = call.message.chat.id,
        message_id = sent_message.message_id
    )

    image_path = selected_prize.get("image")
    image = FSInputFile(image_path)
    await call.message.answer_photo(
        photo=image,
        caption=f"🎉 Поздравляем! Вы выиграли: {selected_prize['name']} — {selected_prize['value']}\n"
                f"Вы можете перевести стоимость подарка на баланс, либо забрать и админ пришлет его вам!",
        reply_markup=get_gift(selected_prize, mode)
    )

@router.callback_query(F.data.startswith("convert_"))
async def convert_to_balance(call: types.CallbackQuery):
    await call.message.delete()

    action, mode, prize_name = call.data.split("_", 2)
    prizes = PRIZES.get(mode, PRIZES["standard"])
    selected_prize = next((p for p in prizes if p["name"] == prize_name), None)

    if not selected_prize:
        await call.message.answer("❌ Приз не найден.")
        return

    # Если нет coin_value — можно парсить из value
    coin_value = selected_prize.get("coin_value")
    if coin_value is None:
        coin_value_str = ''.join(filter(str.isdigit, selected_prize["value"]))
        coin_value = int(coin_value_str)

    await update_balance(call.from_user.id, coin_value)

    await call.message.answer(
        f"🎉 Приз ({selected_prize['name']}) конвертирован в {coin_value}⭐️!",
        reply_markup=replay_menu_roulette()
    )

@router.callback_query(F.data.startswith("take_"))
async def withdraw_gift(call: types.CallbackQuery):
    await call.message.delete()

    _, mode, prize_name = call.data.split("_", 2)
    prizes = PRIZES.get(mode, PRIZES["standard"])
    selected_prize = next((p for p in prizes if p["name"] == prize_name), None)

    if not selected_prize:
        await call.message.answer("❌ Приз не найден.")
        return

    user = call.from_user
    username = f"@{user.username}" if user.username else "(без username)"

    # Отправка админу
    await call.bot.send_message(
        chat_id=ADMIN_ID,
        text=(
            "🎁 Запрос на вывод подарка:\n\n"
            f"👤 Username: {username}\n"
            f"🆔 Telegram ID: {user.id}\n"
            f"🎁 Подарок: {selected_prize['name']} ({selected_prize['value']})"
        )
    )

    # Ответ пользователю
    await call.message.answer(
        "✅ Ваш запрос на вывод подарка отправлен админу. Пожалуйста, ожидайте!",
        reply_markup=replay_menu_roulette()
    )

#Игра в BlackJack
suits = ['♠️', '♥️', '♦️', '♣️']
ranks = {
    'A': 11,  # будем уменьшать до 1, если перебор
    '2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7': 7,
    '8': 8, '9': 9, '10': 10,
    'J': 10, 'Q': 10, 'K': 10
}
deck = [(rank, suit) for suit in suits for rank in ranks]

game_states = {}

def get_card_value(cards):
    total = 0
    aces = 0
    for rank, _ in cards:
        if rank == 'A':
            aces += 1
        else:
            total += ranks[rank]
    for _ in range(aces):
        if total + 11 <= 21:
            total += 11
        else:
            total += 1
    return total

def format_cards(cards):
    return ', '.join(f'{rank}{suit}' for rank, suit in cards)

@router.callback_query(F.data == "blackjack")
async def blackjack_stack(call: types.CallbackQuery):
    await call.message.delete()
    await call.message.answer("BlackJack ♠️\n\n"
                              "Классический blackjack\n"
                              "Собрал 21 - выигрыш х2\n"
                              "Меньше 21 и больше дилера - выигрыш х1.5\n"
                              "Если собрал больше 21 или меньше дилера - ты проиграл\n\n"
                              "💰 Выберите ставку:", reply_markup=stake_menu(game="blackjack"))

@router.callback_query(F.data.startswith("blackjack_") & ~F.data.in_({"blackjack_hit", "blackjack_stand"}))
async def blackjack_game(call: types.CallbackQuery):
    await call.message.delete()
    user_id = call.from_user.id
    data = call.data.split("_")

    if len(data) < 2 or not data[1].isdigit():
        await call.message.answer("⚠️ Некорректная ставка.")
        return

    amount = int(data[1])
    balance = await get_balance(user_id)
    if balance < amount:
        await call.message.answer("❌ Недостаточно средств для игры", reply_markup=try_to_pay())
        return

    game_deck = deck.copy()
    random.shuffle(game_deck)

    # Раздаём начальные карты
    player_cards = [game_deck.pop(), game_deck.pop()]
    dealer_cards = [game_deck.pop(), game_deck.pop()]

    # Сохраняем состояние игры
    game_states[user_id] = {
        "deck": game_deck,
        "player": player_cards,
        "dealer": dealer_cards,
        "amount": amount
    }
    await update_balance(call.from_user.id, -amount)
    await call.message.answer(
        f"🃏 Твои карты: {format_cards(player_cards)} (сумма: {get_card_value(player_cards)})\n"
        f"🤖 Карта дилера: {format_cards([dealer_cards[0]])}, ❓",
        reply_markup=tack_or_ckip()
    )

@router.callback_query(F.data == "blackjack_hit")
async def blackjack_hit(call: types.CallbackQuery):
    user_id = call.from_user.id
    state = game_states.get(user_id)

    if not state:
        await call.message.answer("❌ Игра не найдена.")
        return

    state["player"].append(state["deck"].pop())
    total = get_card_value(state["player"])

    if total > 21:
        await call.message.edit_text(
            f"🃏 Твои карты: {format_cards(state['player'])} (сумма: {total})\n"
            f"💥 Перебор! Ты проиграл {state['amount']}💰",
            reply_markup=replay_menu_blackjack()
        )
        game_states.pop(user_id)
        return

    await call.message.edit_text(
        f"🃏 Твои карты: {format_cards(state['player'])} (сумма: {total})\n"
        f"🤖 Карта дилера: {format_cards([state['dealer'][0]])}, ❓",
        reply_markup=tack_or_ckip()
    )

@router.callback_query(F.data == "blackjack_stand")
async def blackjack_stand(call: types.CallbackQuery):
    user_id = call.from_user.id
    state = game_states.get(user_id)

    if not state:
        await call.message.answer("❌ Игра не найдена.")
        return

    dealer = state["dealer"]
    while get_card_value(dealer) < 17:
        dealer.append(state["deck"].pop())

    player_total = get_card_value(state["player"])
    dealer_total = get_card_value(dealer)

    result_text = (
        f"🃏 Твои карты: {format_cards(state['player'])} (сумма: {player_total})\n"
        f"🤖 Карты дилера: {format_cards(dealer)} (сумма: {dealer_total})\n\n"
    )

    winwin_amount = state['amount'] * 2
    win_amount = state['amount'] * 1.5
    if player_total == 21:
        result_text += f"🎉 Ты выиграл! {winwin_amount}💰"
        await update_balance(user_id, winwin_amount)
    elif dealer_total > 21 or player_total > dealer_total:
        result_text += f"🎉 Ты выиграл! {win_amount}💰"
        await update_balance(user_id, win_amount)
    elif player_total == dealer_total:
        result_text += "🤝 Ничья. Ставка возвращена."
        await update_balance(user_id, state["amount"])
    else:
        result_text += f"💥 Ты проиграл {state['amount']}💰"

    await call.message.edit_text(result_text, reply_markup=replay_menu_blackjack())
    game_states.pop(user_id)

#Rocket game
@router.callback_query(F.data == "rocket")
async def rocket_stake(call: types.CallbackQuery):
    await call.message.delete()
    await call.message.answer("Rocket 🚀\n\n"
                              "Ракета взлетает - множитель растёт\n"
                              "Успей забрать, пока она не рухнула\n"
                              "Выигрыш в твоих руках!\n\n"
                              "💰 Выберите сумму ставки:", reply_markup=stake_menu(game="rocket"))


# Игра "Ракетка"
@router.callback_query(F.data.startswith("rocket_"))
async def rocket_game(call: types.CallbackQuery):
    await call.message.delete()
    amount = int(call.data.split("_")[1])
    telegram_id = call.from_user.id
    balance = await get_balance(telegram_id)

    if balance < amount:
        await call.message.answer("❌ Недостаточно средств для игры", reply_markup=try_to_pay())
        return

    # Снимаем ставку с баланса
    await update_balance(telegram_id, -amount)

    # Генерируем уникальный ID игры
    game_id = str(random.randint(100000, 999999))

    game_states[game_id] = {"stopped": False, "multiplier": 0}
    # Генерируем случайное время игры
    crash_time = random.uniform(0.0,40)

    # Определяем диапазоны множителей и их веса
    multiplier_ranges = [
        (1.0, 1.2), #Очень низкий диапазон
        (1.2, 5.0),  # Низкий диапазон
        (5.0, 10.0),  # Средний диапазон
        (10.0, 100.0)  # Высокий диапазон
    ]
    weights = [0.24, 0.7, 0.05, 0.01]  # Вероятности

    # Выбираем диапазон множителей на основе весов
    selected_range = random.choices(multiplier_ranges, weights=weights, k=1)[0]

    # Генерируем множитель из выбранного диапазона
    max_multiplier = round(random.uniform(selected_range[0], selected_range[1]), 2)

    #max_multiplier = round(random.uniform(1, 5.0), 2)  # Максимальный множитель
    multiplier = 1.0
    step = max_multiplier / (crash_time * 10)  # Шаг увеличения множителя

    # Отправляем начальное сообщение с анимацией
    message = await call.message.answer(
        f"🚀 Ракетка взлетает! Текущий множитель: x{multiplier:.2f}\n"
        f"Ставка: {amount} 💰",
        reply_markup=stop_button(game_id)
    )

    # Анимация множителя
    start_time = asyncio.get_event_loop().time()
    while asyncio.get_event_loop().time() - start_time < crash_time:
        if game_states[game_id]["stopped"]:
            break
        multiplier += step
        if multiplier > max_multiplier:
            multiplier = max_multiplier
        try:
            await message.edit_text(
                f"🚀 Ракетка взлетает! Текущий множитель: x{multiplier:.2f}\n"
                f"Ставка: {amount} 💰",
                reply_markup=stop_button(game_id)
            )
        except TelegramBadRequest:
            # Игнорируем ошибки редактирования (например, если сообщение уже удалено)
            break
        await asyncio.sleep(0.1)

    # Игра завершилась (либо краш, либо остановка игроком)
    if game_states[game_id]["stopped"]:
        winnings = round(amount * game_states[game_id]["multiplier"], 2)
        await update_balance(telegram_id, winnings)
        result_text = (
            f"🎉 Вы остановили игру на множителе x{game_states[game_id]['multiplier']:.2f}!\n"
            f"Вы выиграли: {winnings} 💰\n"
            f"Игра закончилась на x{max_multiplier:.2f}"
        )
    else:
        result_text = (
            f"💥 Ракетка взорвалась на множителе x{multiplier:.2f}!\n"
            f"Вы проиграли ставку: {amount} 💰"
        )

    # Удаляем сообщение с анимацией
    try:
        await message.delete()
    except TelegramBadRequest:
        pass

    # Отправляем результат
    await call.message.answer(result_text, reply_markup=replay_menu_rocket())

    if game_id in game_states:
        del game_states[game_id]

    # Регистрируем обработчик остановки для этой игры
@router.callback_query(F.data.startswith("stop_rocket_"))
async def stop_rocket(call: types.CallbackQuery):
    game_id = call.data.split("_")[-1]
    if game_id in game_states and not game_states[game_id]["stopped"]:
        game_states[game_id]["stopped"] = True
        game_states[game_id]["multiplier"] = float(call.message.text.split("x")[1].split("\n")[0])
        await call.answer("Игра остановлена!")

#Игра Покер
active_poker_games = {}

RANKS = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
SUITS = ['♠️', '♥️', '♦️', '♣️']
RANK_VALUES = {rank: idx + 2 for idx, rank in enumerate(RANKS)}

def create_deck():
    """Создаёт колоду из 52 карт."""
    return [(rank, suit) for rank in RANKS for suit in SUITS]

def card_to_str(card):
    """Преобразует карту в строку, например 'A♠️'."""
    return f"{card[0]}{card[1]}"

def evaluate_hand(all_cards):
    """Оценивает лучшую комбинацию из 7 карт (2 игрока + 5 борда)."""
    best_multiplier = 0
    for hand in combinations(all_cards, 5):
        multiplier = evaluate_five_card_hand(hand)
        if multiplier > best_multiplier:
            best_multiplier = multiplier
    return best_multiplier

def evaluate_five_card_hand(hand):
    """Оценивает комбинацию из 5 карт."""
    # Сортировка по значению номинала
    sorted_hand = sorted(hand, key=lambda c: RANK_VALUES[c[0]], reverse=True)
    hand_ranks = [c[0] for c in sorted_hand]
    hand_suits = [c[1] for c in sorted_hand]
    rank_counts = {rank: hand_ranks.count(rank) for rank in set(hand_ranks)}
    is_flush = len(set(hand_suits)) == 1
    rank_values = [RANK_VALUES[r] for r in hand_ranks]
    rank_values_sorted = sorted(rank_values, reverse=True)
    is_straight = len(set(rank_values)) == 5 and (max(rank_values) - min(rank_values) == 4)
    # Учёт стрита A-2-3-4-5
    if set(rank_values) == {14, 5, 4, 3, 2}:
        is_straight = True
        rank_values_sorted = [5, 4, 3, 2, 1]  # Туз как 1

    # Проверка комбинаций
    if is_flush and is_straight:
        if rank_values_sorted[0] == 14 and rank_values_sorted == [14, 13, 12, 11, 10]:
            return 800  # Роял Флеш
        return 50  # Стрит Флеш
    if 4 in rank_counts.values():
        return 25  # Каре
    if 3 in rank_counts.values() and 2 in rank_counts.values():
        return 8  # Фул Хаус
    if is_flush:
        return 6  # Флеш
    if is_straight:
        return 4  # Стрит
    if 3 in rank_counts.values():
        return 3  # Сет
    if list(rank_counts.values()).count(2) == 2:
        return 2  # Две Пары
    if 2 in rank_counts.values():
        pair_rank = next(r for r, c in rank_counts.items() if c == 2)
        if RANK_VALUES[pair_rank] >= 11:  # J=11, Q=12, K=13, A=14
            return 1  # Пара Валет или выше
    return 0  # Высокая карта или пара ниже Валета

# Выбор ставки для покера
@router.callback_query(F.data == "poker")
async def poker_stake(call: types.CallbackQuery):
    await call.message.delete()
    await call.message.answer("A♥️ Покер\n\n"
                              "Собери одну из комбинаций:\n"
                              "• Пара (Валет или выше) - х1\n"
                              "• Две Пары - х2\n"
                              "• Сет - х3\n"
                              "• Стрит - х4\n"
                              "• Флеш - х6\n"
                              "• Фул Хаус - х8\n"
                              "• Каре - х25\n"
                              "• Стрит флеш - х50\n"
                              "• Роял флеш - х800\n\n"
                              "Выберите сумму ставки:", reply_markup=stake_menu(game="poker"))

# Обработка действий в покере
@router.callback_query(
    (F.data == "poker_continue") |
     (F.data == "poker_raise_2") |
      (F.data == "poker_raise_3") |
       (F.data == "poker_raise_5") |
        (F.data == "poker_allin")
)
async def poker_action(call: types.CallbackQuery):
    await call.message.delete()
    user_id = call.from_user.id
    if user_id not in active_poker_games:
        await call.message.answer("Игра не найдена. Начните заново.")
        return

    game = active_poker_games[user_id]
    action = call.data
    additional = 0
    if action == "poker_raise_2":
        additional = game['initial_bet'] * 1  # Для общей ставки 2x
    elif action == "poker_raise_3":
        additional = game['initial_bet'] * 2  # Для общей ставки 3x
    elif action == "poker_raise_5":
        additional = game['initial_bet'] * 4  # Для общей ставки 5x
    elif action == "poker_allin":
        additional = await get_balance(user_id)

    balance = await get_balance(user_id)
    if balance < additional:
        await call.message.answer("❌ Недостаточно средств для повышения", reply_markup=try_to_pay())
        return

    # Снимаем дополнительную ставку
    await update_balance(user_id, -additional)
    game['total_bet'] += additional

    # Открываем борд
    board_str = " ".join(card_to_str(c) for c in game['board'])
    player_str = " ".join(card_to_str(c) for c in game['player_cards'])
    all_cards = game['player_cards'] + game['board']
    multiplier = evaluate_hand(all_cards)

    # Рассчитываем выигрыш
    win = game['total_bet'] * multiplier
    await update_balance(user_id, win)

    # Названия комбинаций
    combo_names = {
        800: "Роял Флеш",
        50: "Стрит Флеш",
        25: "Каре",
        8: "Фул Хаус",
        6: "Флеш",
        4: "Стрит",
        3: "Сет",
        2: "Две Пары",
        1: "Пара (Валет или выше)"
    }
    combo = combo_names.get(multiplier, "Нет комбинации")

    # Формируем результат
    if multiplier > 0:
        result = f"Вы выиграли {win}! (x{multiplier}) Комбинация: {combo}"
    else:
        result = "Вы проиграли. Нет выигрышной комбинации."

    await call.message.answer(f"Ваши карты: {player_str}\nБорд: {board_str}\n\n{result}", reply_markup=replay_menu_poker())

    # Очищаем состояние игры
    del active_poker_games[user_id]

# Начало игры после выбора ставки
@router.callback_query(F.data.startswith("poker_"))
async def poker_preflop(call: types.CallbackQuery):
    await call.message.delete()
    amount = int(call.data.split("_")[1])
    user_id = call.from_user.id
    balance = await get_balance(user_id)
    if balance < amount:
        await call.message.answer("❌ Недостаточно средств для игры", reply_markup=try_to_pay())
        return

    # Снимаем начальную ставку
    await update_balance(user_id, -amount)

    # Создаём и тасуем колоду, раздаём карты
    game_deck = create_deck()
    random.shuffle(game_deck)
    player_cards = [game_deck.pop(), game_deck.pop()]
    board = [game_deck.pop() for _ in range(5)]

    # Сохраняем состояние игры
    active_poker_games[user_id] = {
        'player_cards': player_cards,
        'board': board,
        'initial_bet': amount,
        'total_bet': amount
    }

    # Показываем карты игрока
    cards_str = " ".join(card_to_str(c) for c in player_cards)
    await call.message.answer(f"Ваши карты: {cards_str}\n\nВыберите действие:", reply_markup=poker_action_menu())

