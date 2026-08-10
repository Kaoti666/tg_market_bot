import os
import asyncio
from aiogram import Bot, Dispatcher
from aiohttp import web
import database as db
from handlers import router

TOKEN = "8677319216:AAHQWaUVz50GFxrNLZdsT1rlOhEh4Y-tF_w"

# Хэндлер веб-сервера для проверки жизнеспособности (Keep-Alive)
async def handle_ping(request):
    return web.Response(text="Бот активен 24/7")

# Фоновая задача для само-пингования (чтобы Render не спал)
async def self_ping_loop():
    await asyncio.sleep(10) # Даем боту запуститься
    url = os.getenv("RENDER_EXTERNAL_URL")
    if not url:
        print("[Keep-Alive] Переменная RENDER_EXTERNAL_URL не задана. Само-пинг отключен.")
        return
    
    import aiohttp
    print(f"[Keep-Alive] Цикл само-пинга запущен для: {url}")
    while True:
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    print(f"[Keep-Alive] Пинг отправлен. Статус ответа: {response.status}")
        except Exception as e:
            print(f"[Keep-Alive] Ошибка при пинге: {e}")
        await asyncio.sleep(600) # Повторяем каждые 10 минут

async def main():
    # Инициализируем базу данных (создаем таблицы, если их нет)
    await db.init_db()

    # Запускаем бота
    bot = Bot(token=TOKEN)
    dp = Dispatcher()
    dp.include_router(router)

    # Настраиваем веб-сервер
    app = web.Application()
    app.router.add_get('/', handle_ping)
    
    port = int(os.getenv("PORT", 8080))
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, '0.0.0.0', port)
    
    # Запускаем всё параллельно
    print("Запуск веб-сервера...")
    await site.start()
    
    print("Запуск фонового пингера...")
    asyncio.create_task(self_ping_loop())
    
    print("Запуск Telegram бота...")
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
