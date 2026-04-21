import asyncio
import sqlite3
from datetime import datetime
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command

API_TOKEN = '8664326249:AAGKd7sua1WvohJOyw41y297S6pkTTWgKvo'
bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# --- Работа с базой данных ---
def init_db():
    conn = sqlite3.connect("reminders.db")
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS reminders 
                      (id INTEGER PRIMARY KEY, chat_id INTEGER, date_time TEXT, text TEXT)''')
    conn.commit()
    conn.close()

def save_reminder(chat_id, date_time, text):
    conn = sqlite3.connect("reminders.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO reminders (chat_id, date_time, text) VALUES (?, ?, ?)", 
                   (chat_id, date_time, text))
    conn.commit()
    conn.close()

# --- Фоновая проверка напоминаний ---
async def check_reminders():
    while True:
        now = datetime.now().strftime("%d.%m.%Y %H:%M")
        conn = sqlite3.connect("reminders.db")
        cursor = conn.cursor()
        
        # Ищем записи, время которых настало или прошло
        cursor.execute("SELECT id, chat_id, text FROM reminders WHERE date_time <= ?", (now,))
        due_reminders = cursor.fetchall()
        
        for rem in due_reminders:
            rem_id, chat_id, text = rem
            try:
                await bot.send_message(chat_id, f"🔔 Умное напоминание:\n\n{text}")
                # Удаляем отправленное напоминание
                cursor.execute("DELETE FROM reminders WHERE id = ?", (rem_id,))
            except Exception as e:
                print(f"Ошибка отправки: {e}")
        
        conn.commit()
        conn.close()
        await asyncio.sleep(30) # Проверка каждые 30 секунд

# --- Обработка команд ---
@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer("🧠 Умные напоминания\nФормат: ДД.ММ.ГГГГ ЧЧ:ММ Текст")

@dp.message()
async def add_reminder(message: types.Message):
    try:
        parts = message.text.split(" ", 2)
        date_time_str = f"{parts[0]} {parts[1]}"
        text = parts[2]
        
        # Проверка корректности даты
        datetime.strptime(date_time_str, "%d.%m.%Y %H:%M")
        
        save_reminder(message.chat.id, date_time_str, text)
        await message.answer(f"✅ Сохранено! Я напомню {date_time_str}")
    except:
        await message.answer("❌ Ошибка! Используй: 31.12.2024 23:59 Праздник")

async def main():
    init_db()
    # Запускаем фоновую проверку
    asyncio.create_task(check_reminders())
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())