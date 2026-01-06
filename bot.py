import os
from aiogram import Bot, Dispatcher, types
from aiogram.types import KeyboardButton, ReplyKeyboardMarkup, WebAppInfo
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from jinja2 import Template
from game_logic import calculate_score, roll_dice

BOT_TOKEN = os.getenv("BOT_TOKEN")  # твой токен Telegram бота
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
app = FastAPI()

# Разрешаем доступ из Telegram WebApp
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключаем вебпапку
app.mount("/webapp", StaticFiles(directory="webapp"), name="webapp")

# Команда /start
@dp.message()
async def start(message: types.Message):
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add(KeyboardButton("Играть в 1000", web_app=WebAppInfo(url="https://yourserver.com/webapp/index.html")))
    await message.answer("Добро пожаловать в Кости 1000!", reply_markup=kb)

# API для получения результатов броска
@app.post("/roll")
async def roll_endpoint(data: dict):
    dice = roll_dice(data.get("dice_count", 6))
    score = calculate_score(dice)
    return {"dice": dice, "score": score}

# Для теста главной страницы
@app.get("/", response_class=HTMLResponse)
async def root():
    with open("webapp/index.html", "r", encoding="utf-8") as f:
        html = f.read()
    return HTMLResponse(content=html)

# Запуск бота через aiogram
if __name__ == "__main__":
    import asyncio
    from aiogram import F
    import uvicorn

    async def main():
        # старт бота
        await dp.start_polling(bot)

    # запускаем WebApp + бота
    uvicorn.run(app, host="0.0.0.0", port=8000)
