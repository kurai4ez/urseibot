import asyncio
from datetime import datetime
from zoneinfo import ZoneInfo

from aiogram import Bot

from database.users import UserRepository
from parsers.groups import GROUPS
from parsers.parser import get_schedule, parse_schedule


CHELYABINSK_TZ = ZoneInfo("Asia/Yekaterinburg")

last_reminder = None

LESSON_STARTS = {
    1: "08:30",
    2: "10:15",
    3: "12:00",
    4: "14:05",
    5: "15:50",
}


REMINDER_TIMES = {
    "08:20": 1,
    "10:05": 2,
    "11:50": 3,
    "13:55": 4,
    "15:40": 5,
}


def get_current_reminder():
    now = datetime.now(CHELYABINSK_TZ)
    current_time = now.strftime("%H:%M")

    lesson_number = REMINDER_TIMES.get(current_time)

    if lesson_number is None:
        return None

    return lesson_number, now.date()


def find_lesson(
    schedule: list[dict],
    lesson_number: int,
    today
):
    lesson_time = LESSON_STARTS[lesson_number]

    for day in schedule:
        if day["date"] != today:
            continue

        for lesson in day["lessons"]:
            if lesson["time"] == lesson_time:
                return lesson

    return None


def format_reminder(lesson: dict):
    room = lesson.get("room") or "не указана"
    teacher = lesson.get("teacher") or "не указан"

    return (
        "🔔 Через 10 минут пара\n\n"
        f"📚 {lesson['subject']}\n"
        f"🕐 {lesson['time']}\n"
        f"🏫 Аудитория: {room}\n"
        f"👨‍🏫 {teacher}"
    )


async def get_group_lesson(group: str, lesson_number: int, today):
    group_id = GROUPS.get(group)

    if group_id is None:
        return None

    raw_schedule = await asyncio.to_thread(
        get_schedule,
        group_id,
    )

    schedule = parse_schedule(raw_schedule)

    return find_lesson(
        schedule=schedule,
        lesson_number=lesson_number,
        today=today,
    )


async def reminder_loop(
    bot: Bot,
    users: UserRepository,
):
    global last_reminder

    while True:
        try:
            reminder = get_current_reminder()

            if reminder is not None:
                lesson_number, today = reminder

                reminder_key = (
                    today,
                    lesson_number,
                )

                if reminder_key != last_reminder:
                    last_reminder = reminder_key

                    reminder_users = await users.get_reminder_users()

                    groups = {}

                    for user in reminder_users:
                        group = user["group"]

                        groups.setdefault(group, []).append(
                            user["user_id"]
                        )

                    for group, user_ids in groups.items():
                        lesson = await get_group_lesson(
                            group,
                            lesson_number,
                            today,
                        )

                        if lesson is None:
                            continue

                        message = format_reminder(lesson)

                        for user_id in user_ids:
                            try:
                                await bot.send_message(
                                    user_id,
                                    message,
                                )
                            except Exception as error:
                                print(
                                    f"Ошибка отправки напоминания "
                                    f"{user_id}: {error}"
                                )

        except Exception as error:
            print(f"Ошибка reminder_loop: {error}")

        await asyncio.sleep(10)