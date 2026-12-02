from aiogram import Router, F
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)

from handlers.schedule import send_schedule


router = Router()


def schedule_changed_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📅 Показать новое расписание",
                    callback_data="show_schedule",
                )
            ]
        ]
    )


@router.callback_query(F.data == "show_schedule")
async def show_schedule(
    callback: CallbackQuery,
    users,
    chats,
):
    await callback.answer()

    await send_schedule(
        message=callback.message,
        users=users,
        chats=chats,
        next_week=False,
    )