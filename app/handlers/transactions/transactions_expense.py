from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.database.enums import (
    EXPENSE_CATEGORY_LABELS,
    TransactionType,
)
from app.database.models import User
from app.database.requests import (
    add_transaction,
    get_account_by_id,
)
from app.keyboards.inline import (
    get_back_menu,
    get_expense_categories_menu,
    get_skip_comment_menu,
)
from app.states.state import AddExpense

router = Router()


@router.callback_query(
    F.data.startswith("expense_category:"), AddExpense.choosing_category
)
async def expense_category_choice_handler(callback: CallbackQuery, state: FSMContext):
    category = callback.data.split(":")[1]
    await state.update_data(category=category)
    await state.set_state(AddExpense.entering_amount)
    await callback.message.edit_text(
        "Введите сумму расхода:",
        reply_markup=get_back_menu(callback_data="expense_category"),
    )
    await callback.answer()


@router.message(AddExpense.entering_amount)
async def expense_enter_amount_handler(message: Message, state: FSMContext):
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
    await state.set_state(AddExpense.entering_comment)
    await message.answer(
        'Введите комментарий(нажмите на "⏭ Пропустить" чтобы не вводить комментарий):',
        reply_markup=get_skip_comment_menu(back_callback="expense_amount"),
    )


async def finish_expense(
    message: Message, state: FSMContext, tg_id: int, comment: str | None, user: User
):
    data = await state.get_data()
    account_id = data["account_id"]
    category = data["category"]
    amount = data["amount"]
    await add_transaction(
        user_id=user.id,
        account_id=account_id,
        transaction_type=TransactionType.EXPENSE.value,
        category=category,
        amount=amount,
        comment=comment,
    )
    if comment is None:
        comment = "-"
    await state.clear()
    await message.answer(
        f"✅ Расход добавлен\nКатегория: {EXPENSE_CATEGORY_LABELS[category]}\nСумма: {amount:.2f} ₽\nКомментарий: {comment}"
    )


@router.message(AddExpense.entering_comment)
async def enter_expense_comment_handler(
    message: Message, state: FSMContext, user: User
):
    if len(message.text) > 100:
        await message.answer("Максимальная длина комментария 100 символов")
        return
    await finish_expense(
        message=message,
        state=state,
        tg_id=message.from_user.id,
        comment=message.text,
        user=user,
    )


@router.callback_query(F.data == "skip_comment", AddExpense.entering_comment)
async def skip_expense_comment_handler(
    callback: CallbackQuery, state: FSMContext, user: User
):
    await callback.answer()
    await finish_expense(
        message=callback.message,
        state=state,
        tg_id=callback.from_user.id,
        comment=None,
        user=user,
    )


@router.callback_query(F.data == "back:expense_category")
async def choose_back_expense_category_handler(
    callback: CallbackQuery, state: FSMContext
):
    await state.set_state(AddExpense.choosing_category)
    await callback.message.edit_text(
        "Выберите категорию расхода:", reply_markup=get_expense_categories_menu()
    )
    await callback.answer()


@router.callback_query(F.data == "back:expense_amount")
async def entering_back_expense_amount_handler(
    callback: CallbackQuery, state: FSMContext
):
    await state.set_state(AddExpense.entering_amount)
    await callback.message.edit_text(
        "Введите сумму расхода:",
        reply_markup=get_back_menu(callback_data="expense_category"),
    )
    await callback.answer()
