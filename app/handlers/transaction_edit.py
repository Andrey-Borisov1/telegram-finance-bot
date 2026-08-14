from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.database.enums import TransactionType
from app.database.models import User
from app.database.requests import (
    get_account_by_id,
    get_transaction_by_id,
    get_user_accounts,
    update_transaction_amount,
    update_transaction_category,
    update_transaction_comment,
    update_transaction_type_and_category,
)
from app.keyboards.inline import (
    get_edit_transaction_fields_menu,
    get_expense_categories_menu,
    get_income_categories_menu,
    get_skip_comment_menu,
)
from app.states.state import EditTransaction, TransactionsHistory
from app.utils.formatters import format_transactions

router = Router()


@router.callback_query(TransactionsHistory.viewing, F.data == "edit_transaction")
async def entering_number_transaction_edit_handler(
    callback: CallbackQuery, state: FSMContext
):
    await state.set_state(EditTransaction.entering_number)
    await callback.message.edit_text("Введите номер транзакции для редактирования:")
    await callback.answer()


@router.message(EditTransaction.entering_number)
async def show_transaction_edit_menu_handler(
    message: Message, state: FSMContext, user: User
):
    try:
        number = int(message.text)
    except ValueError:
        await message.answer("Введите число")
        return
    data = await state.get_data()
    transaction_ids = data["transaction_ids"]
    if number < 1 or number > len(transaction_ids):
        await message.answer(f"Номер должен быть от 1 до {len(transaction_ids)}")
        return
    transaction_id = transaction_ids[number - 1]
    await state.update_data(transaction_id=transaction_id)
    transaction = await get_transaction_by_id(transaction_id)
    if transaction.type == TransactionType.TRANSFER.value:
        await state.clear()
        await message.answer("Перевод редактировать нельзя. Можно только удалить.")
        return
    await state.set_state(EditTransaction.choosing_field)
    text = await build_edit_menu_text(
        tg_id=message.from_user.id,
        user=user,
        state=state,
        prefix="Выберите поле для редактирования:",
    )
    await message.answer(text, reply_markup=get_edit_transaction_fields_menu())


@router.callback_query(EditTransaction.choosing_field, F.data == "edit_field:comment")
async def entering_new_comment_handler(callback: CallbackQuery, state: FSMContext):
    await state.set_state(EditTransaction.entering_comment)
    await callback.message.edit_text(
        "Введите новый комментарий (или нажмите 'Пропустить' чтобы удалить комментарий):",
        reply_markup=get_skip_comment_menu(),
    )
    await callback.answer()


@router.message(EditTransaction.entering_comment)
async def update_comment_handler(message: Message, state: FSMContext):
    data = await state.get_data()
    transaction_id = data["transaction_id"]
    new_comment = message.text.strip()
    if len(new_comment) > 100:
        await message.answer("Максимальная длина комментария 100 символов")
        return
    new_comment = new_comment or None
    await update_transaction_comment(
        transaction_id=transaction_id, new_comment=new_comment
    )
    await state.clear()
    await message.answer("✅ Комментарий обновлён")


@router.callback_query(EditTransaction.entering_comment, F.data == "skip_comment")
async def clear_comment_handler(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    transaction_id = data["transaction_id"]
    await update_transaction_comment(transaction_id=transaction_id, new_comment=None)
    await state.clear()
    await callback.message.edit_text("✅ Комментарий удален")
    await callback.answer()


@router.callback_query(EditTransaction.choosing_field, F.data == "edit_field:category")
async def choose_new_category_handler(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    transaction_id = data["transaction_id"]
    transaction = await get_transaction_by_id(transaction_id=transaction_id)
    await state.set_state(EditTransaction.choosing_new_category)
    if transaction.type == TransactionType.EXPENSE.value:
        await callback.message.edit_text(
            "Выберите новую категорию для расхода:",
            reply_markup=get_expense_categories_menu(),
        )
    elif transaction.type == TransactionType.INCOME.value:
        await callback.message.edit_text(
            "Выберите новую категорию для дохода:",
            reply_markup=get_income_categories_menu(),
        )
    await callback.answer()


@router.callback_query(
    EditTransaction.choosing_new_category,
    F.data.startswith("expense_category:") | F.data.startswith("income_category:"),
)
async def update_category_handler(callback: CallbackQuery, state: FSMContext):
    category = callback.data.split(":")[1]
    data = await state.get_data()
    transaction_id = data["transaction_id"]
    await update_transaction_category(
        transaction_id=transaction_id, new_category=category
    )
    await state.clear()
    await callback.message.edit_text("✅ Категория обновлена")
    await callback.answer()


@router.callback_query(EditTransaction.choosing_field, F.data == "edit_field:amount")
async def entering_new_amount_handler(callback: CallbackQuery, state: FSMContext):
    await state.set_state(EditTransaction.entering_new_amount)
    await callback.message.edit_text("Введите новую сумму:")
    await callback.answer()


@router.message(EditTransaction.entering_new_amount)
async def update_amount_handler(message: Message, state: FSMContext):
    try:
        new_amount = float(message.text.strip())
    except ValueError:
        await message.answer("Введите число")
        return

    if new_amount <= 0:
        await message.answer("Сумма должна быть больше нуля")
        return
    data = await state.get_data()
    transaction_id = data["transaction_id"]
    transaction = await get_transaction_by_id(transaction_id=transaction_id)
    if transaction.type == TransactionType.EXPENSE.value:
        account = await get_account_by_id(account_id=transaction.account_id)
        if account.balance + transaction.amount < new_amount:
            await message.answer("Недостаточно средств на счёте")
            return
    await update_transaction_amount(
        transaction_id=transaction_id, new_amount=new_amount
    )
    await state.clear()
    await message.answer("✅ Сумма обновлена")


@router.callback_query(EditTransaction.choosing_field, F.data == "edit_field:type")
async def choose_new_category_for_new_type_handler(
    callback: CallbackQuery, state: FSMContext, user: User
):
    data = await state.get_data()
    transaction_id = data["transaction_id"]
    transaction = await get_transaction_by_id(transaction_id=transaction_id)
    if transaction.type == TransactionType.EXPENSE.value:
        new_type = TransactionType.INCOME.value
    elif transaction.type == TransactionType.INCOME.value:
        account = await get_account_by_id(account_id=transaction.account_id)
        if account.balance < 2 * transaction.amount:
            text = await build_edit_menu_text(
                user=user,
                tg_id=callback.from_user.id,
                state=state,
                prefix="Недостаточно средств для смены типа на расход. Выберите другое поле для редактирования:",
            )
            await callback.message.edit_text(
                text, reply_markup=get_edit_transaction_fields_menu()
            )
            await callback.answer()  # мы оставляем состояние choosing_field чтобы пользователь при ошибке мог заново выбрать что изменить
            return
        new_type = TransactionType.EXPENSE.value
    await state.update_data(new_type=new_type)
    await state.set_state(EditTransaction.choosing_new_category_after_type_change)
    if new_type == TransactionType.INCOME.value:
        await callback.message.edit_text(
            "Выберите категорию для дохода:", reply_markup=get_income_categories_menu()
        )
    elif new_type == TransactionType.EXPENSE.value:
        await callback.message.edit_text(
            "Выберите категорию для расхода:",
            reply_markup=get_expense_categories_menu(),
        )
    await callback.answer()


@router.callback_query(
    EditTransaction.choosing_new_category_after_type_change,
    F.data.startswith("expense_category:") | F.data.startswith("income_category:"),
)
async def update_type_and_category_handler(callback: CallbackQuery, state: FSMContext):
    new_category = callback.data.split(":")[1]
    data = await state.get_data()
    transaction_id = data["transaction_id"]
    new_type = data["new_type"]
    await update_transaction_type_and_category(
        transaction_id=transaction_id, new_type=new_type, new_category=new_category
    )
    await state.clear()
    await callback.message.edit_text("✅ Тип и категория обновлены")
    await callback.answer()


async def build_edit_menu_text(
    state: FSMContext, user: User, tg_id: int, prefix: str = ""
) -> (
    str
):  # это нужно для норм вывода полей для редактирования при недостатке средств для смены на расход
    data = await state.get_data()
    transaction_id = data["transaction_id"]
    transaction = await get_transaction_by_id(transaction_id)
    accounts = await get_user_accounts(user_id=user.id)
    accounts_map = {account.id: account for account in accounts}
    formatted = format_transactions([transaction], accounts_map, True)
    if prefix:
        return f"{prefix}\n\n{formatted}"
    return formatted
