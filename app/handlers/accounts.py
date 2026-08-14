from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.database.enums import ACCOUNT_TYPE_EMOJI, ACCOUNT_TYPE_LABELS
from app.database.models import User
from app.database.requests import (
    account_name_exists,
    add_account,
    get_user_accounts,
)
from app.keyboards.inline import (
    add_delete_rename_account_menu,
    get_account_action_menu,
    get_account_type_menu,
    get_accounts_menu,
    get_back_menu,
    get_empty_accounts_menu,
)
from app.states.state import AddAccount

router = Router()


@router.message(F.text == "💰 Управление балансами")
async def accounts_handler(message: Message, user: User):
    accounts = await get_user_accounts(user.id)
    if not accounts:
        await message.answer(
            'У вас пока нет счетов. Чтобы создать счет, нажмите на кнопку "Редактировать счета" -> "Добавить счет"',
            reply_markup=get_empty_accounts_menu(),
        )
    else:
        result = ""
        sum_all = 0
        for account in accounts:
            result += f"{ACCOUNT_TYPE_EMOJI[account.type]} {account.name}: {account.balance:.2f} ₽\n"
            sum_all += account.balance
        result += f"\nОбщий баланс: {sum_all:.2f} ₽"  # почему не round? round(5000, 2) вернёт 5000, а не 5000.00, это плохо лучше чтобы везде было 5000,00
        await message.answer(result, reply_markup=get_accounts_menu(accounts=accounts))


@router.callback_query(F.data == "edit_accounts")
async def edit_account_handler(callback: CallbackQuery):
    await callback.message.edit_text(
        "Выберете действие:",
        reply_markup=add_delete_rename_account_menu(),
    )  # edit_text именно изменяет сообщение а не добавляет новое, так не засоряется чат
    await callback.answer()


@router.callback_query(F.data == "add_account")
async def type_account_handler(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "Выберете тип счет:", reply_markup=get_account_type_menu()
    )
    await state.set_state(AddAccount.choosing_type)
    await callback.answer()


@router.callback_query(AddAccount.choosing_type, F.data.startswith("account_type:"))
async def save_type_account_handler(callback: CallbackQuery, state: FSMContext):
    account_type = callback.data.split(":")[1]
    await state.update_data(type=account_type)
    await callback.message.edit_text(
        "Введите имя счета:",
        reply_markup=get_back_menu(callback_data="add_account_type"),
    )
    await state.set_state(AddAccount.entering_name)
    await callback.answer()


@router.message(AddAccount.entering_name)
async def process_name(message: Message, state: FSMContext, user: User):
    name = message.text.strip()
    if not name:
        await message.answer('Введите имя счёта:(пример: "Кожанный кошелек")')
        return
    if len(name) > 20:
        await message.answer("Имя счета не должно превышать 20 символов")
        return
    flag = await account_name_exists(user_id=user.id, name=name)
    if flag:
        await message.answer(f"Счёт с именем {name} уже существует, введите другое")
        return
    await state.update_data(name=name)
    await state.set_state(AddAccount.entering_balance)
    await message.answer(
        "Введите стартовый баланс счета(можно просто ввести 0):",
        reply_markup=get_back_menu(callback_data="add_account_name"),
    )


@router.message(AddAccount.entering_balance)
async def process_balance(message: Message, state: FSMContext, user: User):
    try:
        balance = float(message.text)
    except ValueError:
        await message.answer("Введите число, например: 5000")
        return
    if balance < 0:
        await message.answer("Баланс не может быть отрицательным")
        return
    await state.update_data(balance=balance)
    data = await state.get_data()
    await add_account(
        user_id=user.id, type=data["type"], name=data["name"], balance=data["balance"]
    )
    await state.clear()
    await message.answer(
        f'✅ Счёт "{data["name"]}" ({ACCOUNT_TYPE_LABELS[data["type"]]}) создан!\nСтартовый баланс: {data["balance"]} ₽'
    )


@router.callback_query(F.data.startswith("account_action:"))
async def account_action_handler(callback: CallbackQuery):
    account_id = int(callback.data.split(":")[1])
    await callback.message.edit_text(
        "Выберите действие:",
        reply_markup=get_account_action_menu(account_id=account_id),
    )
    await callback.answer()


@router.callback_query(F.data == "back:add_account_type")
async def choose_cancel_type_account(callback: CallbackQuery, state: FSMContext):
    await state.set_state(AddAccount.choosing_type)
    await callback.message.edit_text(
        "Выберите тип счёта:", reply_markup=get_account_type_menu()
    )
    await callback.answer()


@router.callback_query(F.data == "back:add_account_name")
async def entering_cancel_name_account(callback: CallbackQuery, state: FSMContext):
    await state.set_state(AddAccount.entering_name)
    await callback.message.edit_text(
        "Введите имя счёта:",
        reply_markup=get_back_menu(callback_data="add_account_type"),
    )
    await callback.answer()
