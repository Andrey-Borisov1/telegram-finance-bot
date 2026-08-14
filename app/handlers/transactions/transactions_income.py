from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.database.enums import (
    INCOME_CATEGORY_LABELS,
    TransactionType,
)
from app.database.models import User
from app.database.requests import add_transaction
from app.keyboards.inline import (
    get_back_menu,
    get_income_categories_menu,
    get_skip_comment_menu,
)
from app.states.state import AddIncome

router = Router()


@router.callback_query(
    F.data.startswith("income_category:"), AddIncome.choosing_category
)
async def income_category_choice_handler(callback: CallbackQuery, state: FSMContext):
    category = callback.data.split(":")[1]
    await state.update_data(category=category)
    await state.set_state(AddIncome.entering_amount)
    await callback.message.edit_text(
        "Введите сумму дохода:", reply_markup=get_back_menu("income_category")
    )
    await callback.answer()


@router.message(AddIncome.entering_amount)
async def income_enter_amount_handler(message: Message, state: FSMContext):
    try:
        amount = float(message.text)
    except ValueError:
        await message.answer("Введите число, например: 500")
        return
    if amount <= 0:
        await message.answer("Сумма должна быть больше нуля")
        return
    await state.update_data(amount=amount)
    await state.set_state(AddIncome.entering_comment)
    await message.answer(
        'Введите комментарий(нажмите на "⏭ Пропустить" чтобы не вводить комментарий):',
        reply_markup=get_skip_comment_menu(back_callback="income_amount"),
    )


async def finish_income(
    message: Message, state: FSMContext, tg_id: int, comment: str | None, user: User
):
    data = await state.get_data()
    account_id = data["account_id"]
    category = data["category"]
    amount = data["amount"]
    await add_transaction(
        user_id=user.id,
        account_id=account_id,
        transaction_type=TransactionType.INCOME.value,
        category=category,
        amount=amount,
        comment=comment,
    )
    if comment is None:
        comment = "-"
    await state.clear()
    await message.answer(
        f"✅ Доход добавлен\nКатегория: {INCOME_CATEGORY_LABELS[category]}\nСумма: {amount:.2f} ₽\nКомментарий: {comment}"
    )


@router.message(AddIncome.entering_comment)
async def enter_income_comment_handler(message: Message, state: FSMContext, user: User):
    if len(message.text) > 100:
        await message.answer("Максимальная длина комментария 100 символов")
        return
    await finish_income(
        message=message,
        state=state,
        tg_id=message.from_user.id,
        comment=message.text,
        user=user,
    )


@router.callback_query(F.data == "skip_comment", AddIncome.entering_comment)
async def skip_income_comment_handler(
    callback: CallbackQuery, state: FSMContext, user: User
):
    await callback.answer()
    await finish_income(
        message=callback.message,
        state=state,
        tg_id=callback.from_user.id,
        comment=None,
        user=user,
    )


@router.callback_query(F.data == "back:income_category")
async def choose_back_income_category_handler(
    callback: CallbackQuery, state: FSMContext
):
    await state.set_state(AddIncome.choosing_category)
    await callback.message.edit_text(
        "Выберите категорию дохода:", reply_markup=get_income_categories_menu()
    )
    await callback.answer()


@router.callback_query(F.data == "back:income_amount")
async def entering_back_income_amount_handler(
    callback: CallbackQuery, state: FSMContext
):
    await state.set_state(AddIncome.entering_amount)
    await callback.message.edit_text(
        "Введите сумму дохода:", reply_markup=get_back_menu("income_category")
    )
    await callback.answer()
