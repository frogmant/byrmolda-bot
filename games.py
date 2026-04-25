# games.py
import random

SYMBOLS = ['🍒', '🍋', '🍊', '⭐', '💎', '7️⃣']
WORK_PHRASES = [
    "🧹 Подмёл  пол в бурмолде",
    "🍸 Ч разнёс коктейли ддрунам",
    "🃏 Помог крупье почисать яйцо",
    "🪑 Протёр всем головку в зале",
    "💡 Заменил перегоревшие дилдоки",
    "🎰 Протёр слот-машины от спермыи"
]

def play_slots(bet: int) -> tuple:
    result = [random.choice(SYMBOLS) for _ in range(3)]

    if result[0] == result[1] == result[2]:
        if result[0] == '7️⃣':
            return result, bet * 50, '🎉 ДЖЕКПОТ! ТРИ СЕМЁРКИ!'
        elif result[0] == '💎':
            return result, bet * 25, '💎 ТРИ АЛМАЗА!'
        else:
            return result, bet * 5, '🎰 Три одинаковых!'
    elif len(set(result)) == 2:
        return result, bet * 2, '🆗 Два одинаковых!'

    return result, 0, '😢 Не повезло...'

def play_dice(bet: int, guess: int) -> tuple:
    if guess < 1 or guess > 6:
        return 0, 0, '❌ Число должно быть от 1 до 6!'

    roll = random.randint(1, 6)
    if roll == guess:
        return roll, bet * 6, f'🎯 Угадал! Выпало {roll}'
    return roll, 0, f'😢 Мимо. Выпало {roll}, ты загадал {guess}'

def play_coinflip(bet: int, side: str) -> tuple:
    sides = ['heads', 'tails']
    result = random.choice(sides)

    if result == side:
        return result, bet * 2, f'🪙 {result} — угадал!'
    return result, 0, f'🪙 {result} — не угадал...'

def get_work_reward() -> tuple:
    amount = random.randint(30, 80)
    phrase = random.choice(WORK_PHRASES)
    return amount, phrase