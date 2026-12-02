import asyncio
import os

from aiogram import Bot, Dispatcher
from dotenv import load_dotenv

from reminder import reminder_loop
from schedule_check import schedule_checker_loop, test_schedule_change

from database.connection import Database
from database.users import UserRepository
from database.chats import ChatRepository
from database.schedules import ScheduleRepository

from handlers.start import router as start_router
from handlers.group import router as group_router
from handlers.schedule import router as schedule_router
from handlers.stats import router as stats_router
from handlers.remind import router as remind_router
from handlers.schedule_change import router as schedule_change_router
from handlers.teacher import router as teacher_router

load_dotenv()


async def main():
    bot = Bot(token=os.getenv("BOT_TOKEN"))
    dp = Dispatcher()

    # Подключаем БД
    db = Database()
    await db.connect()

    # Создаём репозитории
    users = UserRepository(db)
    chats = ChatRepository(db)
    schedules = ScheduleRepository(db)


    schedule_task\
        = asyncio.create_task(
        schedule_checker_loop(
            bot=bot,
            users=users,
            schedules=schedules,
        )
    )
    reminder_task = asyncio.create_task(
        reminder_loop(bot, users)
    )
    # Подключаем handlers
    dp.include_router(start_router)
    dp.include_router(group_router)
    dp.include_router(schedule_router)
    dp.include_router(stats_router)
    dp.include_router(remind_router)

    dp.include_router(teacher_router)

    print("🤖 Бот запущен")

    try:
        await dp.start_polling(
            bot,
            users=users,
            chats=chats,
        )


    finally:
        schedule_task.cancel()
        try:
            await schedule_task
        except asyncio.CancelledError:
            pass
        reminder_task.cancel()
        try:
            await reminder_task
        except asyncio.CancelledError:
            pass
        await db.close()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())