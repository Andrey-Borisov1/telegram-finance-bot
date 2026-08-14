from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.database.requests import (
    delete_transaction,
)
from app.keyboards.inline import (
    get_confirm_delete_transaction_menu,
)
from app.states.state import TransactionsHistory

router = Router()


@router.callback_query(TransactionsHistory.viewing, F.data == "delete_transaction")
async def ask_transaction_number_handler(callback: CallbackQuery, state: FSMContext):
    await state.set_state(TransactionsHistory.deleting_number)
    await callback.message.edit_text("Введите номер транзакции для удаления:")
    await callback.answer()


@router.message(TransactionsHistory.deleting_number)
async def ask_confirm_delete_handler(message: Message, state: FSMContext):
    text = message.text
    try:
        number = int(text)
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
    await state.set_state(TransactionsHistory.confirming_delete)
    await message.answer(
        "Уверены? Транзакция будет удалена безвозвратно.",
        reply_markup=get_confirm_delete_transaction_menu(),
    )


@router.callback_query(
    TransactionsHistory.confirming_delete, F.data == "confirm_delete_transaction"
)
async def confirm_delete_transaction_handler(
    callback: CallbackQuery, state: FSMContext
):
    data = await state.get_data()
    transaction_id = data["transaction_id"]
    await delete_transaction(transaction_id=transaction_id)
    await state.clear()
    await callback.message.edit_text("✅ Транзакция удалена")
    await callback.answer()


@router.callback_query(
    TransactionsHistory.confirming_delete, F.data == "cancel_delete_transaction"
)
async def cancel_delete_transaction_handler(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("Удаление отменено")
    await callback.answer()
