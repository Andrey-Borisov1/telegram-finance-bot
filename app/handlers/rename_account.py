from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.database.models import User
from app.database.requests import (
    account_name_exists,
    get_user_accounts,
    rename_account,
)
from app.keyboards.inline import get_accounts_selection_menu
from app.states.state import RenameAccount

router = Router()


@router.callback_query(F.data == "rename_account")
async def choose_account_handler(
    callback: CallbackQuery, state: FSMContext, user: User
):
    accounts = await get_user_accounts(user_id=user.id)
    if not accounts:
        await callback.message.edit_text("У вас нет счетов для переименования")
        await callback.answer()
        return
    await state.set_state(RenameAccount.choosing_account)
    await callback.message.edit_text(
        "Выберите счёт для переименования:",
        reply_markup=get_accounts_selection_menu(
            accounts=accounts, callback_prefix="rename_account"
        ),
    )
    await callback.answer()


@router.callback_query(
    F.data.startswith("rename_account:"), RenameAccount.choosing_account
)
async def entering_new_name_handler(callback: CallbackQuery, state: FSMContext):
    account_id = int(callback.data.split(":")[1])
    await state.update_data(account_id=account_id)
    await state.set_state(RenameAccount.entering_new_name)
    await callback.message.edit_text("Введите новое имя счёта:")
    await callback.answer()


@router.message(RenameAccount.entering_new_name)
async def finish_rename_handler(message: Message, state: FSMContext, user: User):
    new_name = message.text.strip()
    if not new_name:
        await message.answer('Введите новое имя счёта:(пример: "Кожанный кошелек")')
        return
    if len(new_name) > 20:
        await message.answer("Имя счета не должно превышать 20 символов")
        return

    data = await state.get_data()
    account_id = data["account_id"]
    if await account_name_exists(
        user_id=user.id, name=new_name, exclude_account_id=account_id
    ):
        await message.answer(f"Счёт с именем {new_name} уже существует, введите другое")
        return
    await rename_account(account_id=account_id, new_name=new_name)
    await state.clear()
    await message.answer(f'✅ Счёт переименован в "{new_name}"')
