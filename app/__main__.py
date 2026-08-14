import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand

from app.database.engine import init_db
from app.handlers import router as main_router
from app.middlewares import LoggingMiddleware, UserMiddleware
from app.settings import SETTINGS
from app.storage import get_events_isolation, get_storage

logging.basicConfig(
    level=logging.INFO,  # Debug будет скрыто
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(
    __name__
)  # создает объект для записи лога имя совпадает с именем файла


async def main():
    bot = Bot(token=SETTINGS.BOT_TOKEN.get_secret_value())
    dp = Dispatcher(storage=get_storage(), events_isolation=get_events_isolation())
    await init_db()  # Импорт routers

    logger.info(
        "✅ Таблицы созданы"
    )  # здесь используем наш объект лога и выводим ифнормацию

    await bot.set_my_commands(
        [
            BotCommand(command="start", description="Запустить бота"),
            BotCommand(command="help", description="Справка"),
            BotCommand(command="cancel", description="Отменить действие"),
        ]
    )
    dp.message.middleware(UserMiddleware())
    dp.callback_query.middleware(UserMiddleware())
    dp.message.middleware(LoggingMiddleware())
    dp.callback_query.middleware(LoggingMiddleware())
    dp.include_router(main_router)
    logger.info("🚀 Бот запущен!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
