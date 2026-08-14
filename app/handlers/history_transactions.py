from datetime import datetime

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.database.models import User
from app.database.requests import (
    get_last_transactions,
    get_transactions_by_date,
    get_user_accounts,
)
from app.keyboards.inline import (
    get_accounts_selection_menu,
    get_back_menu,
    get_history_count_menu,
    get_history_mode_menu,
    get_transactions_actions_menu,
)
from app.states.state import TransactionsHistory
from app.utils.formatters import format_transactions

router = Router()


@router.callback_query(F.data == "transactions_history")
async def choose_account_for_history_handler(
    callback: CallbackQuery, state: FSMContext, user: User
):
    accounts = await get_user_accounts(user_id=user.id)
    if not accounts:
        await callback.message.edit_text("Нет счетов для просмотра истории")
        await callback.answer()
        return
    await state.set_state(TransactionsHistory.choosing_account)
    await callback.message.edit_text(
        "Выберите счет для просмотра истории:",
        reply_markup=get_accounts_selection_menu(
            accounts=accounts, callback_prefix="history_account", include_all=True
        ),
    )
    await callback.answer()


@router.callback_query(
    TransactionsHistory.choosing_account, F.data.startswith("history_account:")
)
async def choose_mode_history_handler(callback: CallbackQuery, state: FSMContext):
    raw = callback.data.split(":")[1]
    if raw == "all":
        account_id = None
    else:
        account_id = int(raw)
    await state.update_data(account_id=account_id)
    await state.set_state(TransactionsHistory.choosing_mode)
    await callback.message.edit_text(
        "Выберите режим просмотра:", reply_markup=get_history_mode_menu()
    )
    await callback.answer()


@router.callback_query(
    TransactionsHistory.choosing_mode, F.data.startswith("history_mode:")
)
async def branching_mode_handler(callback: CallbackQuery, state: FSMContext):
    mode = callback.data.split(":")[1]
    if mode == "latest":
        await state.set_state(TransactionsHistory.choosing_count)
        await callback.message.edit_text(
            "Выберите количество:", reply_markup=get_history_count_menu()
        )
    elif mode == "date":
        await state.set_state(TransactionsHistory.entering_date)
        await callback.message.edit_text(
            "Введите дату в формате: 12.04.2026",
            reply_markup=get_back_menu(callback_data="history_mode"),
        )
    await callback.answer()


@router.callback_query(
    TransactionsHistory.choosing_count, F.data.startswith("history_count:")
)
async def latest_transactions_handler(
    callback: CallbackQuery, state: FSMContext, user: User
):
    count = int(callback.data.split(":")[1])
    data = await state.get_data()
    account_id = data["account_id"]
    transactions = await get_last_transactions(
        user_id=user.id, account_id=account_id, limit=count
    )
    if not transactions:
        await state.clear()
        await callback.message.edit_text("Транзакций не найдено.")
        await callback.answer()
        return
    accounts = await get_user_accounts(user_id=user.id)
    accounts_map = {
        account.id: account for account in accounts
    }  # создаем словарь формата: "айди счета: сам счет"
    show_account_name = account_id is None  # если none то true
    await state.update_data(
        transaction_ids=[t.id for t in transactions]
    )  # для удаления и редакции транзакций забираем их айди
    await state.set_state(TransactionsHistory.viewing)
    await callback.message.edit_text(
        format_transactions(
            transactions=transactions,
            accounts_map=accounts_map,
            show_account_name=show_account_name,
        ),
        reply_markup=get_transactions_actions_menu(),
    )
    await callback.answer()


@router.message(TransactionsHistory.entering_date)
async def date_transactions_handler(message: Message, state: FSMContext, user: User):
    text = message.text.strip()
    try:
        date = datetime.strptime(text, "%d.%m.%Y")
    except ValueError:
        await message.answer("Неверный формат. Пример: 12.04.2026")
        return
    parsed_date = date.date()
    data = await state.get_data()
    account_id = data["account_id"]
    transactions = await get_transactions_by_date(
        user_id=user.id, account_id=account_id, date=parsed_date
    )
    if not transactions:
        await state.clear()
        await message.answer("Транзакций не найдено.")
        return
    accounts = await get_user_accounts(user_id=user.id)
    accounts_map = {
        account.id: account for account in accounts
    }  # создаем словарь формата: "айди счета: сам счет"
    show_account_name = account_id is None  # если none то true
    await state.update_data(
        transaction_ids=[t.id for t in transactions]
    )  # для удаления и редакции транзакций забираем их айди
    await state.set_state(TransactionsHistory.viewing)
    await message.answer(
        format_transactions(
            transactions=transactions,
            accounts_map=accounts_map,
            show_account_name=show_account_name,
        ),
        reply_markup=get_transactions_actions_menu(),
    )


@router.callback_query(F.data == "back:history_account")
async def choose_back_accounts_history(
    callback: CallbackQuery, state: FSMContext, user: User
):
    accounts = await get_user_accounts(user_id=user.id)
    await state.set_state(TransactionsHistory.choosing_account)
    await callback.message.edit_text(
        "Выберите счёт для просмотра истории:",
        reply_markup=get_accounts_selection_menu(
            accounts=accounts, callback_prefix="history_account", include_all=True
        ),
    )
    await callback.answer()


@router.callback_query(F.data == "back:history_mode")
async def choose_back_mode_history(callback: CallbackQuery, state: FSMContext):
    await state.set_state(TransactionsHistory.choosing_mode)
    await callback.message.edit_text(
        "Выберите режим просмотра:", reply_markup=get_history_mode_menu()
    )
    await callback.answer()
