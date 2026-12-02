import asyncio
from io import BytesIO

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    BufferedInputFile,
)

from TeacherParser import (
    TEACHERS_MATH_INF_56,
    T_M_U_48,
    TEACHERS_OBSH_GUM_55,
    TEACHERS_EKON_BLYA_47,
    get_cur_week_teachers,
    get_next_week_teachers,
    create_teacher_schedule_image,
)


router = Router()


teacher_states = {}


def departments_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Учителя математики и информатики",
                    callback_data="depart_56",
                )
            ],
            [
                InlineKeyboardButton(
                    text="Учителя менеджмента и управления",
                    callback_data="depart_48",
                )
            ],
            [
                InlineKeyboardButton(
                    text="Учителя общественных и гуманитарных",
                    callback_data="depart_55",
                )
            ],
            [
                InlineKeyboardButton(
                    text="Учителя экономики",
                    callback_data="depart_47",
                )
            ],
        ]
    )


async def send_teacher_schedule(
    message: Message,
    chat_id: int,
    teacher_name: str,
    is_next_week: bool,
):
    try:
        if is_next_week:
            schedule_data = await asyncio.to_thread(
                get_next_week_teachers,
                teacher_name,
            )
            week_text = "Следующая неделя"
        else:
            schedule_data = await asyncio.to_thread(
                get_cur_week_teachers,
                teacher_name,
            )
            week_text = "Текущая неделя"

        if not schedule_data:
            await message.answer(
                "❌ Нет расписания на эту неделю"
            )
            return

        image = create_teacher_schedule_image(
            schedule_data,
            f"{week_text} - {teacher_name.title()}",
        )

        bio = BytesIO()

        try:
            image.save(
                bio,
                format="PNG",
                optimize=True,
            )

            bio.seek(0)

            photo = BufferedInputFile(
                bio.read(),
                filename="teacher_schedule.png",
            )

        finally:
            image.close()
            bio.close()

        if is_next_week:
            week_button = InlineKeyboardButton(
                text="📅 Текущая неделя",
                callback_data="switch_week_current",
            )
        else:
            week_button = InlineKeyboardButton(
                text="➡️ Следующая неделя",
                callback_data="switch_week_next",
            )

        keyboard = InlineKeyboardMarkup(
            inline_keyboard=[
                [week_button],
                [
                    InlineKeyboardButton(
                        text="🔄 Другой учитель",
                        callback_data="change_teacher",
                    )
                ],
            ]
        )

        await message.answer_photo(
            photo=photo,
            reply_markup=keyboard,
        )

    except Exception as error:
        print(
            f"Ошибка получения расписания "
            f"преподавателя {teacher_name}: {error}"
        )

        await message.answer(
            "❌ Ошибка при получении расписания"
        )


@router.message(Command("teacher"))
async def teacher_cmd(message: Message):
    await message.answer(
        "Выберите тип:",
        reply_markup=departments_keyboard(),
    )


@router.callback_query(F.data.startswith("depart_"))
async def handle_depart(callback: CallbackQuery):
    depart_id = callback.data.split("_", 1)[1]

    if depart_id == "56":
        teachers_dict = TEACHERS_MATH_INF_56

    elif depart_id == "48":
        teachers_dict = T_M_U_48

    elif depart_id == "55":
        teachers_dict = TEACHERS_OBSH_GUM_55

    elif depart_id == "47":
        teachers_dict = TEACHERS_EKON_BLYA_47

    else:
        await callback.answer(
            "❌ Неизвестный отдел"
        )
        return

    teacher_buttons = []
    row = []

    for teacher in sorted(teachers_dict):
        short_name = teacher.split()[0].title()

        row.append(
            InlineKeyboardButton(
                text=short_name,
                callback_data=f"teacher_{teacher}",
            )
        )

        if len(row) == 2:
            teacher_buttons.append(row)
            row = []

    if row:
        teacher_buttons.append(row)

    teacher_buttons.append(
        [
            InlineKeyboardButton(
                text="⬅️ Назад",
                callback_data="back_to_depart",
            )
        ]
    )

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=teacher_buttons
    )

    await callback.message.edit_text(
        "Выберите преподавателя:",
        reply_markup=keyboard,
    )

    await callback.answer()


@router.callback_query(F.data.startswith("teacher_"))
async def handle_teacher_selection(
    callback: CallbackQuery,
):
    teacher_name = callback.data.removeprefix(
        "teacher_"
    )

    chat_id = callback.message.chat.id

    teacher_states[chat_id] = {
        "teacher": teacher_name,
        "is_next_week": False,
    }

    await callback.answer()

    await send_teacher_schedule(
        message=callback.message,
        chat_id=chat_id,
        teacher_name=teacher_name,
        is_next_week=False,
    )


@router.callback_query(
    F.data.in_({
        "switch_week_next",
        "switch_week_current",
    })
)
async def handle_week_switch(
    callback: CallbackQuery,
):
    chat_id = callback.message.chat.id

    state = teacher_states.get(chat_id)

    if not state:
        await callback.answer(
            "Сначала выберите преподавателя"
        )
        return

    is_next_week = (
        callback.data == "switch_week_next"
    )

    state["is_next_week"] = is_next_week

    await callback.answer()

    await send_teacher_schedule(
        message=callback.message,
        chat_id=chat_id,
        teacher_name=state["teacher"],
        is_next_week=is_next_week,
    )


@router.callback_query(F.data == "change_teacher")
async def handle_teacher_change(
    callback: CallbackQuery,
):
    await callback.answer()

    await callback.message.answer(
        "Выберите тип:",
        reply_markup=departments_keyboard(),
    )


@router.callback_query(F.data == "back_to_depart")
async def handle_back_to_depart(
    callback: CallbackQuery,
):
    await callback.answer()

    await callback.message.edit_text(
        "Выберите тип:",
        reply_markup=departments_keyboard(),
    )