from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery

from app.database.models import User
from app.database.requests import (
    delete_account,
    get_account_by_id,
    get_account_transactions_count,
    get_user_accounts,
)
from app.keyboards.inline import (
    get_accounts_selection_menu,
    get_confirm_delete_menu,
)
from app.states.state import DeleteAccount

router = Router()


@router.callback_query(F.data == "delete_account")
async def choose_account_for_delete_handler(
    callback: CallbackQuery, state: FSMContext, user: User
):
    accounts = await get_user_accounts(user_id=user.id)
    if not accounts:
        await callback.message.edit_text("У вас нет счетов для удаления")
        await callback.answer()
        return
    await state.set_state(DeleteAccount.choosing_account)
    await callback.message.edit_text(
        "Выберите счет для удаления:",
        reply_markup=get_accounts_selection_menu(
            accounts=accounts, callback_prefix="delete_account"
        ),
    )
    await callback.answer()


@router.callback_query(
    DeleteAccount.choosing_account, F.data.startswith("delete_account:")
)
async def choose_delete_handler(callback: CallbackQuery, state: FSMContext):
    account_id = int(callback.data.split(":")[1])
    await state.update_data(account_id=account_id)
    account = await get_account_by_id(account_id=account_id)
    count_transactions = await get_account_transactions_count(account_id=account_id)
    await state.set_state(DeleteAccount.confirming)
    await callback.message.edit_text(
        f'Вы удаляете счёт "{account.name}" и {count_transactions} транзакций. Это действие нельзя отменить.\nВыберите: Да/Нет ниже',
        reply_markup=get_confirm_delete_menu(account_id=account_id),
    )
    await callback.answer()


@router.callback_query(DeleteAccount.confirming, F.data.startswith("confirm_delete:"))
async def confirm_delete_handler(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    account_id = data["account_id"]
    await delete_account(account_id=account_id)
    await state.clear()
    await callback.message.edit_text("✅ Счёт удалён")
    await callback.answer()


@router.callback_query(DeleteAccount.confirming, F.data == "cancel_delete")
async def cancel_delete_handler(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("Удаление отменено")
    await callback.answer()
