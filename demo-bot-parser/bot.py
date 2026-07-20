"""
🔍 Демо-бот-парсер для сбора данных с сайтов
Стек: Python, Aiogram 3.x, BeautifulSoup, SQLite
"""

import asyncio
import logging
import os
import sqlite3
from datetime import datetime

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from dotenv import load_dotenv

from parser import Parser

load_dotenv()
logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
parser = Parser()


# === БАЗА ДАННЫХ ===
def init_db():
    conn = sqlite3.connect("parsed_data.db")
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source TEXT,
        title TEXT,
        link TEXT,
        price TEXT,
        created_at TEXT
    )""")
    conn.commit()
    conn.close()


def save_results(data: list):
    conn = sqlite3.connect("parsed_data.db")
    c = conn.cursor()
    for item in data:
        c.execute(
            "INSERT INTO results (source, title, link, price, created_at) VALUES (?, ?, ?, ?, ?)",
            (item.get("source", ""), item.get("title", ""),
             item.get("link", ""), item.get("price", ""),
             datetime.now().isoformat()),
        )
    conn.commit()
    conn.close()


# === КЛАВИАТУРА ===
def main_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🔍 Парсить сейчас")],
            [KeyboardButton(text="📊 Статистика")],
        ],
        resize_keyboard=True,
    )


# === ХЕНДЛЕРЫ ===
@dp.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        f"👋 Здравствуйте, {message.from_user.first_name}!\n\n"
        f"Я — демо-бот-парсер.\n"
        f"Умею собирать данные с сайтов и выводить результаты.\n\n"
        f"Нажми «🔍 Парсить сейчас» для демонстрации.",
        reply_markup=main_keyboard(),
    )


@dp.message(F.text == "🔍 Парсить сейчас")
async def parse_now(message: Message):
    await message.answer("🔄 Начинаю парсинг... Это может занять несколько секунд.")

    try:
        results = parser.parse_habr_articles()
        if not results:
            results = parser.parse_example_data()

        save_results(results)

        # Отправляем результаты
        msg = f"✅ Найдено {len(results)} результатов:\n\n"
        for i, item in enumerate(results[:5], 1):
            msg += f"{i}. <b>{item['title']}</b>\n"
            if item.get("price"):
                msg += f"   💰 {item['price']}\n"
            msg += f"   🔗 {item['link']}\n\n"

        await message.answer(msg, parse_mode="HTML")

        if len(results) > 5:
            await message.answer(
                f"📎 Показано 5 из {len(results)} результатов.\n"
                f"Полные данные сохранены в базу."
            )

    except Exception as e:
        await message.answer(f"❌ Ошибка парсинга: {e}")


@dp.message(F.text == "📊 Статистика")
async def show_stats(message: Message):
    conn = sqlite3.connect("parsed_data.db")
    c = conn.cursor()
    c.execute("SELECT COUNT(*), COUNT(DISTINCT source) FROM results")
    total, sources = c.fetchone()
    conn.close()
    await message.answer(
        f"📊 Статистика парсинга:\n\n"
        f"📦 Всего записей: {total}\n"
        f"🌐 Источников: {sources}\n"
        f"🕐 Последний парсинг: {datetime.now().strftime('%d.%m.%Y %H:%M')}"
    )


@dp.message(Command("admin_export"))
async def admin_export(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    conn = sqlite3.connect("parsed_data.db")
    c = conn.cursor()
    c.execute("SELECT source, title, link, price FROM results ORDER BY id DESC LIMIT 20")
    rows = c.fetchall()
    conn.close()

    if not rows:
        await message.answer("База пуста.")
        return

    text = "📁 Последние 20 записей:\n\n"
    for src, title, link, price in rows:
        text += f"• {title} — {link}\n"

    # Если текст слишком длинный — отправляем файлом
    if len(text) > 4000:
        with open("export.txt", "w", encoding="utf-8") as f:
            f.write(text)
        await message.answer_document(
            types.FSInputFile("export.txt"),
            caption="📁 Экспорт данных парсинга",
        )
    else:
        await message.answer(text)


async def main():
    init_db()
    print("🔍 Бот-парсер запущен!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
