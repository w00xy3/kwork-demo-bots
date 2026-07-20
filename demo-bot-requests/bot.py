"""
🤖 Демо-бот для приёма заявок и консультаций
Стек: Python, Aiogram 3.x, SQLite
"""

import asyncio
import logging
import os
import sqlite3
from datetime import datetime

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())


# === БАЗА ДАННЫХ ===
def init_db():
    conn = sqlite3.connect("requests.db")
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        phone TEXT,
        question TEXT,
        created_at TEXT
    )""")
    conn.commit()
    conn.close()


def save_request(name: str, phone: str, question: str):
    conn = sqlite3.connect("requests.db")
    c = conn.cursor()
    c.execute(
        "INSERT INTO requests (name, phone, question, created_at) VALUES (?, ?, ?, ?)",
        (name, phone, question, datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


# === СОСТОЯНИЯ ===
class RequestForm(StatesGroup):
    name = State()
    phone = State()
    question = State()


# === КЛАВИАТУРА ===
def main_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📝 Оставить заявку")]],
        resize_keyboard=True,
    )


# === ХЕНДЛЕРЫ ===
@dp.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        f"👋 Здравствуйте, {message.from_user.first_name}!\n\n"
        f"Я — демо-бот для приёма заявок.\n"
        f"Нажмите «📝 Оставить заявку», чтобы связаться с нами.",
        reply_markup=main_keyboard(),
    )


@dp.message(F.text == "📝 Оставить заявку")
async def start_request(message: Message, state: FSMContext):
    await state.set_state(RequestForm.name)
    await message.answer("Введите ваше имя:")


@dp.message(RequestForm.name)
async def process_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(RequestForm.phone)
    await message.answer("Введите ваш номер телефона:")


@dp.message(RequestForm.phone)
async def process_phone(message: Message, state: FSMContext):
    await state.update_data(phone=message.text)
    await state.set_state(RequestForm.question)
    await message.answer("Опишите ваш вопрос:")


@dp.message(RequestForm.question)
async def process_question(message: Message, state: FSMContext):
    data = await state.get_data()
    name = data["name"]
    phone = data["phone"]
    question = message.text

    save_request(name, phone, question)

    # Уведомление админу
    if ADMIN_ID:
        await bot.send_message(
            ADMIN_ID,
            f"📩 Новая заявка!\n\n"
            f"👤 Имя: {name}\n"
            f"📞 Телефон: {phone}\n"
            f"❓ Вопрос: {question}",
        )

    await message.answer(
        f"✅ Спасибо, {name}! Ваша заявка принята.\n"
        f"Мы свяжемся с вами в ближайшее время.",
        reply_markup=main_keyboard(),
    )
    await state.clear()


@dp.message(Command("admin_stats"))
async def admin_stats(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    conn = sqlite3.connect("requests.db")
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM requests")
    count = c.fetchone()[0]
    conn.close()
    await message.answer(f"📊 Всего заявок: {count}")


async def main():
    init_db()
    print("🤖 Бот для заявок запущен!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
