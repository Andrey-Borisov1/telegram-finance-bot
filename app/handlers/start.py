from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from app.keyboards.reply import get_main_menu

router = Router()

HELP_TEXT = "🤖 Я Финансовый бот\n🔱 Developer: Andorio1\n✉️ Telegram: @Andorio1_Borisov\n🐈‍⬛GitHub: https://github.com/Andrey-Borisov1\n\n Что я умею:\n💰 Управление балансами — счета, добавление транзакций (расход/доход/перевод), редактирование\n📊 Сводка — статистика по категориям за 1/3/6/9/12 месяцев\n📜 История транзакций — просмотр, удаление, редактирование\n\nКоманды:\n/start — запустить бота\n/help — эта справка\n/cancel — отменить текущее действие"


@router.message(Command("start"))
async def start_command_handler(message: Message):
    await message.answer(
        f"Привет, {message.from_user.first_name}!\n{HELP_TEXT}",
        reply_markup=get_main_menu(),
    )


@router.message(Command("cancel"))
async def cancel_action_handler(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Действие отменено. Используйте меню.")


@router.message(Command("help"))
async def help_handler(message: Message):
    await message.answer(HELP_TEXT)
