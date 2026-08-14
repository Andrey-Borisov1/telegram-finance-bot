from aiogram.types import KeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder


def get_main_menu():
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text="💰 Управление балансами"))
    builder.add(KeyboardButton(text="📊 Сводка"))
    return builder.as_markup(resize_keyboard=True)
