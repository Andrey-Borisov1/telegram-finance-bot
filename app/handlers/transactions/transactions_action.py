from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery

from app.database.enums import (
    TransactionType,
)
from app.database.models import User
from app.database.requests import (
    get_user_accounts,
)
from app.keyboards.inline import (
    get_account_action_menu,
    get_accounts_selection_menu,
    get_expense_categories_menu,
    get_income_categories_menu,
)
from app.states.state import AddExpense, AddIncome, AddTransfer

router = Router()


@router.callback_query(F.data.startswith("action:"))
async def action_choice_handler(callback: CallbackQuery, state: FSMContext, user: User):
    type_account_id = callback.data.split(":")
    action_type = type_account_id[1]
    account_id = int(type_account_id[2])
    await state.update_data(account_id=account_id)
    if action_type == TransactionType.EXPENSE.value:
        await state.set_state(AddExpense.choosing_category)
        await callback.message.edit_text(
            "Выберите категорию расхода:", reply_markup=get_expense_categories_menu()
        )
    elif action_type == TransactionType.INCOME.value:
        await state.set_state(AddIncome.choosing_category)
        await callback.message.edit_text(
            "Выберите категорию дохода:", reply_markup=get_income_categories_menu()
        )
    elif action_type == TransactionType.TRANSFER.value:
        accounts = await get_user_accounts(user.id)
        if len(accounts) <= 1:
            await state.clear()
            await callback.message.edit_text("Для перевода нужно минимум 2 счёта")
            await callback.answer()
            return
        await state.set_state(AddTransfer.choosing_to_account)
        await callback.message.edit_text(
            "Выберите на какой счет вы хотите сделать перевод:\nВнимание! Переводы между счетами не учитываются в сводке расходов и доходов.",
            reply_markup=get_accounts_selection_menu(
                accounts=accounts,
                callback_prefix="transfer_to",
                exclude_account_id=account_id,
            ),
        )
    await callback.answer()


@router.callback_query(F.data == "back:action")
async def action_back_handler(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    account_id = data["account_id"]
    await state.set_state(None)
    await callback.message.edit_text(
        "Выберите действие:",
        reply_markup=get_account_action_menu(account_id=account_id),
    )
    await callback.answer()
