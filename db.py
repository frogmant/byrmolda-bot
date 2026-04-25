# db.py
import sqlite3
from datetime import datetime, timedelta

def init_db():
    conn = sqlite3.connect('casino.db')
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            balance INTEGER DEFAULT 500,
            total_won INTEGER DEFAULT 0,
            total_lost INTEGER DEFAULT 0,
            games_played INTEGER DEFAULT 0,
            last_daily TEXT,
            last_work TEXT,
            created_at TEXT DEFAULT (datetime('now', '+3 hours'))
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            type TEXT,
            amount INTEGER,
            game TEXT,
            details TEXT,
            created_at TEXT DEFAULT (datetime('now', '+3 hours'))
        )
    ''')

    conn.commit()
    conn.close()

def get_user(user_id: int):
    conn = sqlite3.connect('casino.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
    user = cursor.fetchone()
    conn.close()
    return user

def create_user(user_id: int, username: str, first_name: str):
    conn = sqlite3.connect('casino.db')
    cursor = conn.cursor()
    cursor.execute(
        'INSERT OR IGNORE INTO users (user_id, username, first_name) VALUES (?, ?, ?)',
        (user_id, username, first_name)
    )
    conn.commit()
    conn.close()

def get_balance(user_id: int) -> int:
    conn = sqlite3.connect('casino.db')
    cursor = conn.cursor()
    cursor.execute('SELECT balance FROM users WHERE user_id = ?', (user_id,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else 0

def update_balance(user_id: int, amount: int):
    conn = sqlite3.connect('casino.db')
    cursor = conn.cursor()
    cursor.execute('UPDATE users SET balance = balance + ? WHERE user_id = ?', (amount, user_id))
    conn.commit()
    conn.close()

def add_transaction(user_id: int, trans_type: str, amount: int, game: str = None, details: str = None):
    conn = sqlite3.connect('casino.db')
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO transactions (user_id, type, amount, game, details) VALUES (?, ?, ?, ?, ?)',
        (user_id, trans_type, amount, game, details)
    )
    conn.commit()
    conn.close()

def can_get_daily(user_id: int) -> bool:
    conn = sqlite3.connect('casino.db')
    cursor = conn.cursor()
    cursor.execute('SELECT last_daily FROM users WHERE user_id = ?', (user_id,))
    result = cursor.fetchone()
    conn.close()

    if not result or not result[0]:
        return True

    last = datetime.fromisoformat(result[0])
    return datetime.now() - last > timedelta(hours=23)

def set_daily(user_id: int):
    conn = sqlite3.connect('casino.db')
    cursor = conn.cursor()
    cursor.execute('UPDATE users SET last_daily = ? WHERE user_id = ?',
                   (datetime.now().isoformat(), user_id))
    conn.commit()
    conn.close()

def get_top_players(limit: int = 10):
    conn = sqlite3.connect('casino.db')
    cursor = conn.cursor()
    cursor.execute('SELECT first_name, balance, games_played FROM users ORDER BY balance DESC LIMIT ?', (limit,))
    top = cursor.fetchall()
    conn.close()
    return top

def get_stats(user_id: int):
    conn = sqlite3.connect('casino.db')
    cursor = conn.cursor()
    cursor.execute('SELECT total_won, total_lost, games_played, balance FROM users WHERE user_id = ?', (user_id,))
    result = cursor.fetchone()
    conn.close()
    if result:
        return {'won': result[0], 'lost': result[1], 'games': result[2], 'balance': result[3]}
    return {'won': 0, 'lost': 0, 'games': 0, 'balance': 0}

def update_stats(user_id: int, won: bool, amount: int):
    conn = sqlite3.connect('/home/frogmant/casino.db')
    cursor = conn.cursor()
    if won:
        cursor.execute('UPDATE users SET total_won = total_won + ?, games_played = games_played + 1 WHERE user_id = ?',
                      (amount, user_id))
    else:
        cursor.execute('UPDATE users SET total_lost = total_lost + ?, games_played = games_played + 1 WHERE user_id = ?',
                      (amount, user_id))
    conn.commit()
    conn.close()

def update_work_time(user_id: int):
    conn = sqlite3.connect('casino.db')
    cursor = conn.cursor()
    cursor.execute('UPDATE users SET last_work = ? WHERE user_id = ?',
                  (datetime.now().isoformat(), user_id))
    conn.commit()
    conn.close()

def get_last_work(user_id: int):
    conn = sqlite3.connect('casino.db')
    cursor = conn.cursor()
    cursor.execute('SELECT last_work FROM users WHERE user_id = ?', (user_id,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else None