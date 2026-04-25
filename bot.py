# bot.py
import asyncio
from aiogram import Bot, Dispatcher, Router
from aiogram.types import Message
from aiogram.filters import Command
from datetime import datetime, timedelta

from config import BOT_TOKEN
from db import init_db, get_user, create_user, get_balance, update_balance, add_transaction
from db import can_get_daily, set_daily, get_top_players, get_stats, update_stats
from db import update_work_time, get_last_work
from games import play_slots, play_dice, play_coinflip, get_work_reward

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
router = Router()

DAILY_BONUS = 2500
WORK_COOLDOWN = timedelta(hours=2)

# /start
@router.message(Command("start"))
async def cmd_start(message: Message):
    user_id = message.from_user.id
    username = message.from_user.username or "unknown"
    first_name = message.from_user.first_name or "Игрок"

    if not get_user(user_id):
        create_user(user_id, username, first_name)
        await message.answer(
            f"🎰 Добро пожаловать в Lucky Casino, *{first_name}*!\n\n"
            f"Ты получаешь *500* 🪙 стартового капитала.\n\n"
            f"📋 Команды:\n"
            f"/profile — профиль\n"
            f"/daily — бонус (100 🪙)\n"
            f"/work — работа\n"
            f"/slots 50 — слоты\n"
            f"/dice 50 4 — угадай число\n"
            f"/coin 50 орёл — монетка\n"
            f"/top — топ игроков",
            parse_mode="Markdown"
        )
    else:
        await message.answer(
            f"С возвращением, *{first_name}* и артем! 🎰\n/profile — посмотреть баланс",
            parse_mode="Markdown"
        )

# /profile
@router.message(Command("profile"))
async def cmd_profile(message: Message):
    user_id = message.from_user.id
    stats = get_stats(user_id)

    if not get_user(user_id):
        await message.answer("Сначала /start!")
        return

    text = (
        f"👤 *{message.from_user.first_name}*\n"
        f"💰 Баланс: *{stats['balance']}* 🪙\n"
        f"🎮 Игр: *{stats['games']}*\n"
        f"📈 Выиграно: *{stats['won']}* 🪙\n"
        f"📉 Проиграно: *{stats['lost']}* 🪙"
    )
    await message.answer(text, parse_mode="Markdown")

# /daily
@router.message(Command("daily"))
async def cmd_daily(message: Message):
    user_id = message.from_user.id

    if not get_user(user_id):
        await message.answer("Сначала /start!")
        return

    if can_get_daily(user_id):
        update_balance(user_id, DAILY_BONUS)
        set_daily(user_id)
        add_transaction(user_id, 'daily', DAILY_BONUS, None, 'Ежедневный  кредит для депа для артема')
        bal = get_balance(user_id)
        await message.answer(f"🎁 +{DAILY_BONUS} 🪙! Балик: *{bal}* 🪙", parse_mode="Markdown")
    else:
        await message.answer("⏰ Ты уже проебал сегодня. Приходи завтра нахуй!")

# /work
@router.message(Command("work"))
async def cmd_work(message: Message):
    user_id = message.from_user.id

    if not get_user(user_id):
        await message.answer("Сначала /start!")
        return

    last = get_last_work(user_id)
    if last:
        last_time = datetime.fromisoformat(last)
        if datetime.now() - last_time < WORK_COOLDOWN:
            remaining = WORK_COOLDOWN - (datetime.now() - last_time)
            h = remaining.seconds // 3600
            m = (remaining.seconds % 3600) // 60
            await message.answer(f"⏰ Отдохни ещё {h}ч {m}мин")
            return

    amount, phrase = get_work_reward()
    update_balance(user_id, amount)
    update_work_time(user_id)
    add_transaction(user_id, 'work', amount, None, phrase)
    bal = get_balance(user_id)

    await message.answer(f"{phrase}\n💵 +{amount} 🪙\n💰 Баланс: *{bal}* 🪙", parse_mode="Markdown")

# /slots
@router.message(Command("slots"))
async def cmd_slots(message: Message):
    user_id = message.from_user.id

    if not get_user(user_id):
        await message.answer("Сначала /start!")
        return

    args = message.text.split()
    if len(args) < 2:
        await message.answer("🎰 `/slots 50` — ставка 50 🪙", parse_mode="Markdown")
        return

    try:
        bet = int(args[1])
    except:
        await message.answer("❌ Ставка — число!")
        return

    balance = get_balance(user_id)
    if bet > balance:
        await message.answer(f"❌ У тебя только *{balance}* 🪙", parse_mode="Markdown")
        return
    if bet < 1 or bet > 5000:
        await message.answer("❌ Ставка от 1 до 5000")
        return

    result, win, desc = play_slots(bet)
    net = win - bet
    update_balance(user_id, net)
    update_stats(user_id, win > 0, bet)
    add_transaction(user_id, 'slots', net, 'slots', f"{' '.join(result)} — {desc}")

    display = f"[ {result[0]} | {result[1]} | {result[2]} ]"
    new_bal = get_balance(user_id)

    text = f"🎰 *Слоты*\n\n{display}\n\n{desc}\n\n"
    text += f"{'🎉 Выигрыш' if win > 0 else '😢 Проигрыш'}: {'+' + str(win) if win > 0 else '-' + str(bet)} 🪙\n"
    text += f"💰 Баланс: *{new_bal}* 🪙"

    await message.answer(text, parse_mode="Markdown")

# /dice
@router.message(Command("dice"))
async def cmd_dice(message: Message):
    user_id = message.from_user.id

    if not get_user(user_id):
        await message.answer("Сначала /start!")
        return

    args = message.text.split()
    if len(args) < 3:
        await message.answer("🎲 `/dice 50 4` — ставка 50, число 4", parse_mode="Markdown")
        return

    try:
        bet = int(args[1])
        guess = int(args[2])
    except:
        await message.answer("❌ Ставка и число — цифры!")
        return

    if guess < 1 or guess > 6:
        await message.answer("❌ Число от 1 до 6")
        return

    balance = get_balance(user_id)
    if bet > balance:
        await message.answer(f"❌ У тебя только *{balance}* 🪙", parse_mode="Markdown")
        return
    if bet < 1 or bet > 5000:
        await message.answer("❌ Ставка от 1 до 5000")
        return

    roll, win, desc = play_dice(bet, guess)
    net = win - bet
    update_balance(user_id, net)
    update_stats(user_id, win > 0, bet)
    add_transaction(user_id, 'dice', net, 'dice', f"{guess}→{roll}")

    faces = ['', '1️⃣', '2️⃣', '3️⃣', '4️⃣', '5️⃣', '6️⃣']
    new_bal = get_balance(user_id)

    text = f"🎲 *Дайс*\n\nКубик: {faces[roll]}\nТы: {faces[guess]}\n\n{desc}\n\n"
    text += f"{'🎉 Выигрыш' if win > 0 else '😢 Проигрыш'}: {'+' + str(win) if win > 0 else '-' + str(bet)} 🪙\n"
    text += f"💰 Баланс: *{new_bal}* 🪙"

    await message.answer(text, parse_mode="Markdown")

# /coin
@router.message(Command("coin"))
async def cmd_coin(message: Message):
    user_id = message.from_user.id

    if not get_user(user_id):
        await message.answer("Сначала /start!")
        return

    args = message.text.split()
    if len(args) < 3:
        await message.answer("🪙 `/coin 100 орёл`", parse_mode="Markdown")
        return

    try:
        bet = int(args[1])
    except:
        await message.answer("❌ Ставка — число!")
        return

    side_input = args[2].lower()
    if side_input in ['орёл', 'орел', 'heads', 'head', 'о']:
        side = 'heads'
        side_name = 'Орёл 🦅'
    elif side_input in ['решка', 'решк', 'tails', 'tail', 'р']:
        side = 'tails'
        side_name = 'Решка 👑'
    else:
        await message.answer("❌ орёл или решка?")
        return

    balance = get_balance(user_id)
    if bet > balance:
        await message.answer(f"❌ У тебя только *{balance}* 🪙", parse_mode="Markdown")
        return
    if bet < 1 or bet > 5000:
        await message.answer("❌ Ставка от 1 до 5000")
        return

    result, win, desc = play_coinflip(bet, side)
    net = win - bet
    result_name = 'Орёл 🦅' if result == 'heads' else 'Решка 👑'

    update_balance(user_id, net)
    update_stats(user_id, win > 0, bet)
    add_transaction(user_id, 'coinflip', net, 'coinflip', f"{side_name}→{result_name}")

    new_bal = get_balance(user_id)

    text = f"🪙 *Монетка*\n\nТы: {side_name}\nВыпало: {result_name}\n\n{desc}\n\n"
    text += f"{'🎉 Выигрыш' if win > 0 else '😢 Проигрыш'}: {'+' + str(win) if win > 0 else '-' + str(bet)} 🪙\n"
    text += f"💰 Баланс: *{new_bal}* 🪙"

    await message.answer(text, parse_mode="Markdown")

# /top
@router.message(Command("top"))
async def cmd_top(message: Message):
    top = get_top_players(10)

    if not top:
        await message.answer("Игроков пока нет!")
        return

    medals = ['🥇', '🥈', '🥉']
    text = "🏆 *Топ-10*\n\n"
    for i, p in enumerate(top):
        medal = medals[i] if i < 3 else f"{i+1}."
        name = p[0] or "Игрок"
        text += f"{medal} *{name}* — {p[1]} 🪙 (игр: {p[2]})\n"

    await message.answer(text, parse_mode="Markdown")

# Запуск
async def main():
    init_db()
    print("✅ База готова")
    dp.include_router(router)
    print("🤖 Бот запущен!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())