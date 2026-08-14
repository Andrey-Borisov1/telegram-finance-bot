import logging
from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import CallbackQuery, Message, TelegramObject

logger = logging.getLogger(__name__)


class LoggingMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[
            [TelegramObject, dict[str, Any]], Awaitable[Any]
        ],  # Callable[...] — "это функция, которую можно вызвать". [TelegramObject, Dict[str, Any]] — "принимает два аргумента: TelegramObject и Dict". Awaitable[Any] — "возвращает нечто, что можно await-ить". "handler — это async-функция, принимает событие и словарь, возвращает что угодно". TelegramObject Это общий класс в aiogram, от которого наследуются все события
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        user = event.from_user
        if isinstance(event, Message):
            text = event.text
        elif isinstance(event, CallbackQuery):
            text = event.data
        else:
            text = None  # тогда в логе будет ...
        event_type = type(event).__name__
        if user is None:
            user_info = "unknown"
        else:
            user_info = f"tg_id={user.id}, username={user.username}"
        logger.info(f"{event_type} from {user_info}: {text}")
        return await handler(event, data)
