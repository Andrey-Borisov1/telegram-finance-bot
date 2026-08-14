from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.database.models import User
from app.database.requests import (
    get_summary_data,
    get_user_accounts,
)
from app.keyboards.inline import (
    get_accounts_selection_menu,
    get_summary_period_menu,
)
from app.states.state import Summary
from app.utils.formatters import format_summary

router = Router()


@router.message(F.text == "📊 Сводка")
async def choose_account_for_summary_handler(
    message: Message, state: FSMContext, user: User
):
    accounts = await get_user_accounts(user_id=user.id)
    if not accounts:
        await message.answer("У вас нет счетов для сводки")
        return
    await state.set_state(Summary.choosing_account)
    await message.answer(
        "Выберите счёт для сводки:",
        reply_markup=get_accounts_selection_menu(
            accounts=accounts, callback_prefix="summary_account", include_all=True
        ),
    )


@router.callback_query(Summary.choosing_account, F.data.startswith("summary_account:"))
async def choose_period_for_summary_handler(callback: CallbackQuery, state: FSMContext):
    raw = callback.data.split(":")[1]
    if raw == "all":
        account_id = None
    else:
        account_id = int(raw)
    await state.update_data(account_id=account_id)
    await state.set_state(Summary.choosing_period)
    await callback.message.edit_text(
        "Выберите период:", reply_markup=get_summary_period_menu()
    )
    await callback.answer()


@router.callback_query(Summary.choosing_period, F.data.startswith("summary_period:"))
async def show_summary_handler(callback: CallbackQuery, state: FSMContext, user: User):
    months = int(callback.data.split(":")[1])
    FSM_data = await state.get_data()
    account_id = FSM_data["account_id"]
    data = await get_summary_data(
        user_id=user.id, account_id=account_id, days=months * 30
    )
    text = format_summary(data=data, period=months)
    await state.clear()
    await callback.message.edit_text(text)
    await callback.answer()


@router.callback_query(F.data == "back:summary_account")
async def choose_back_account_summary(
    callback: CallbackQuery, state: FSMContext, user: User
):
    accounts = await get_user_accounts(user_id=user.id)
    await state.set_state(Summary.choosing_account)
    await callback.message.edit_text(
        "Выберите счёт для сводки:",
        reply_markup=get_accounts_selection_menu(
            accounts=accounts, callback_prefix="summary_account", include_all=True
        ),
    )
    await callback.answer()
