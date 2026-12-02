from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

router = Router()


@router.message(Command("remind"))
async def remind_handler(
    message: Message,
    users
):
    user_id = message.from_user.id

    group = await users.get_group(user_id)

    if not group:
        await message.answer(
            "❌ Сначала выбери группу через /setgr"
        )
        return

    reminders_enabled = await users.get_reminders_enabled(user_id)

    if reminders_enabled:
        await users.set_reminders(user_id, False)

        await message.answer(
            "🔕 Напоминания выключены."
        )
    else:
        await users.set_reminders(user_id, True)

        await message.answer(
            "🔔 Напоминания включены!\n\n"
            "Напоминание происходит за 10 минут до начала."
        )