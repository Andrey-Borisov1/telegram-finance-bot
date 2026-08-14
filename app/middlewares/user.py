from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

from app.database.requests import add_user, get_user


class UserMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[
            [TelegramObject, dict[str, Any]], Awaitable[Any]
        ],  # Callable[...] — "это функция, которую можно вызвать". [TelegramObject, Dict[str, Any]] — "принимает два аргумента: TelegramObject и Dict". Awaitable[Any] — "возвращает нечто, что можно await-ить". "handler — это async-функция, принимает событие и словарь, возвращает что угодно". TelegramObject Это общий класс в aiogram, от которого наследуются все события
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        if not hasattr(event, "from_user") or event.from_user is None:
            return await handler(event, data)
        tg_id = event.from_user.id
        user = await get_user(tg_id=tg_id)
        if user is None:
            user = await add_user(
                tg_id=event.from_user.id,
                username=event.from_user.username,
                first_name=event.from_user.first_name,
                last_name=event.from_user.last_name,
            )
        data["user"] = user
        return await handler(event, data)
