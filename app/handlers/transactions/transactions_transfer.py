from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.database.enums import ACCOUNT_TYPE_EMOJI, TransactionType
from app.database.models import User
from app.database.requests import (
    add_transaction,
    get_account_by_id,
    get_user_accounts,
)
from app.keyboards.inline import (
    get_accounts_selection_menu,
    get_back_menu,
    get_skip_comment_menu,
)
from app.states.state import AddTransfer

router = Router()


@router.callback_query(
    F.data.startswith("transfer_to:"), AddTransfer.choosing_to_account
)
async def to_account_handler(callback: CallbackQuery, state: FSMContext):
    to_account_id = int(callback.data.split(":")[1])
    await state.update_data(to_account_id=to_account_id)
    await state.set_state(AddTransfer.entering_amount)
    await callback.message.edit_text(
        "Введите сумму перевода:", reply_markup=get_back_menu("transfer_to_account")
    )
    await callback.answer()


@router.message(AddTransfer.entering_amount)
async def tranfer_entering_amount(message: Message, state: FSMContext):
    try:
        amount = float(message.text)
    except ValueError:
        await message.answer("Введите число, например: 500")
        return
    if amount <= 0:
        await message.answer("Сумма должна быть больше нуля")
        return
    data = await state.get_data()
    account_id = data["account_id"]
    account = await get_account_by_id(account_id=account_id)
    if account.balance < amount:
        await message.answer(
            f"Недостаточно средств на счёте.\nБаланс: {account.balance:.2f} ₽"
        )
        return
    await state.update_data(amount=amount)
    await state.set_state(AddTransfer.entering_comment)
    await message.answer(
        'Введите комментарий(нажмите на "⏭ Пропустить" чтобы не вводить комментарий):',
        reply_markup=get_skip_comment_menu(back_callback="transfer_amount"),
    )


@router.message(AddTransfer.entering_comment)
async def enter_transfer_comment_handler(
    message: Message, state: FSMContext, user: User
):
    if len(message.text) > 100:
        await message.answer("Максимальная длина комментария 100 символов")
        return
    await finish_transfer(
        message=message,
        state=state,
        tg_id=message.from_user.id,
        comment=message.text,
        user=user,
    )


@router.callback_query(F.data == "skip_comment", AddTransfer.entering_comment)
async def skip_transfer_comment_handler(
    callback: CallbackQuery, state: FSMContext, user: User
):
    await callback.answer()
    await finish_transfer(
        message=callback.message,
        state=state,
        tg_id=callback.from_user.id,
        comment=None,
        user=user,
    )


async def finish_transfer(
    message: Message, state: FSMContext, tg_id: int, comment: str | None, user: User
):
    data = await state.get_data()
    account_id = data["account_id"]
    to_account_id = data["to_account_id"]
    amount = data["amount"]
    account = await get_account_by_id(account_id=account_id)
    to_account = await get_account_by_id(account_id=to_account_id)
    await add_transaction(
        user_id=user.id,
        account_id=account_id,
        transaction_type=TransactionType.TRANSFER.value,
        amount=amount,
        to_account_id=to_account_id,
        comment=comment,
    )
    if comment is None:
        comment = "-"

    await state.clear()
    await message.answer(
        f"✅ Перевод c {ACCOUNT_TYPE_EMOJI[account.type]} {account.name} в {ACCOUNT_TYPE_EMOJI[to_account.type]} {to_account.name} добавлен\nСумма: {amount:.2f} ₽\nКомментарий: {comment}"
    )


@router.callback_query(F.data == "back:transfer_to_account")
async def choose_back_to_account_handler(
    callback: CallbackQuery, state: FSMContext, user: User
):
    data = await state.get_data()
    account_id = data["account_id"]
    accounts = await get_user_accounts(user_id=user.id)
    await state.set_state(AddTransfer.choosing_to_account)
    await callback.message.edit_text(
        "Выберите на какой счёт вы хотите сделать перевод:",
        reply_markup=get_accounts_selection_menu(
            accounts, callback_prefix="transfer_to", exclude_account_id=account_id
        ),
    )
    await callback.answer()


@router.callback_query(F.data == "back:transfer_amount")
async def entering_back_amout_transfer_handler(
    callback: CallbackQuery, state: FSMContext
):
    await state.set_state(AddTransfer.entering_amount)
    await callback.message.edit_text(
        "Введите сумму перевода:",
        reply_markup=get_back_menu(callback_data="transfer_to_account"),
    )
    await callback.answer()
