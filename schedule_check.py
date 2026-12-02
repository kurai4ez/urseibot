import asyncio
import hashlib
import json
from aiogram import Bot

from database.users import UserRepository
from handlers.schedule_change import schedule_changed_keyboard

from database.schedules import ScheduleRepository
from parsers.groups import GROUPS
from parsers.parser import get_schedule, parse_schedule


def get_schedule_hash(schedule: list[dict]) -> str:
    data = json.dumps(
        schedule,
        ensure_ascii=False,
        sort_keys=True,
        default=str,
    )

    return hashlib.sha256(
        data.encode("utf-8")
    ).hexdigest()


async def check_group_schedule(
    group_name: str,
    schedules: ScheduleRepository,
):
    group_id = GROUPS.get(group_name)

    if group_id is None:
        print(f"⚠️ Группа не найдена: {group_name}")
        return False

    raw_schedule = await asyncio.to_thread(
        get_schedule,
        group_id,
    )

    schedule = parse_schedule(raw_schedule)

    new_hash = get_schedule_hash(schedule)
    old_hash = await schedules.get_hash(group_name)

    # Первый запуск — просто сохраняем расписание.
    if old_hash is None:
        await schedules.save_hash(
            group_name,
            new_hash,
        )

        print(f"📥 Сохранили расписание: {group_name}")
        return False

    # Расписание не изменилось.
    if old_hash == new_hash:
        return False

    # Расписание изменилось.
    await schedules.save_hash(
        group_name,
        new_hash,
    )

    print(f"🔄 Расписание изменилось: {group_name}")

    return True

async def check_all_schedules(
    schedules: ScheduleRepository,
):
    changed_groups = []

    for group_name in GROUPS:
        try:
            changed = await check_group_schedule(
                group_name,
                schedules,
            )

            if changed:
                changed_groups.append(group_name)

        except Exception as error:
            print(
                f"❌ Ошибка проверки {group_name}: {error}"
            )

    return changed_groups

async def notify_group_users(
    bot: Bot,
    users: UserRepository,
    group_name: str,
):
    user_ids = await users.get_users_by_group(
        group_name
    )

    for user_id in user_ids:
        try:
            await bot.send_message(
                user_id,
                (
                    "⚠️ Расписание изменилось!\n\n"
                    f"В расписании группы {group_name} "
                    "произошли изменения.\n\n"
                    "Нажми кнопку ниже, чтобы посмотреть "
                    "актуальное расписание."
                ),
                reply_markup=schedule_changed_keyboard(),
            )

        except Exception as error:
            print(
                f"❌ Ошибка отправки уведомления "
                f"{user_id}: {error}"
            )

async def schedule_checker_loop(
    bot: Bot,
    users: UserRepository,
    schedules: ScheduleRepository,
):
    while True:
        print("🔎 Проверяем расписание...")

        try:
            changed_groups = await check_all_schedules(
                schedules
            )

            if changed_groups:
                print(
                    "🔄 Изменилось расписание:",
                    ", ".join(changed_groups),
                )

                for group_name in changed_groups:
                    await notify_group_users(
                        bot=bot,
                        users=users,
                        group_name=group_name,
                    )
            else:
                print("✅ Изменений нет")

        except Exception as error:
            print(
                f"❌ Ошибка проверки расписания: {error}"
            )

        await asyncio.sleep(3 * 60 * 60)

async def test_schedule_change(
    bot: Bot,
    users: UserRepository,
):
    await notify_group_users(
        bot=bot,
        users=users,
        group_name="ЮД-301",
    )