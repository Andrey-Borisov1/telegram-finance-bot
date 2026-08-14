from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.database.enums import (
    ACCOUNT_TYPE_EMOJI,
    EXPENSE_CATEGORY_LABELS,
    INCOME_CATEGORY_LABELS,
    AccountType,
    ExpenseCategory,
    IncomeCategory,
    TransactionType,
)
from app.database.models import Account


def get_empty_accounts_menu():
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(
            text="📝 Редактировать счета", callback_data="edit_accounts"
        )
    )
    return builder.as_markup()


def add_delete_rename_account_menu():
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(text="➕ Добавить счёт", callback_data="add_account")
    )
    builder.add(
        InlineKeyboardButton(text="🗑 Удалить счёт", callback_data="delete_account")
    )
    builder.add(
        InlineKeyboardButton(
            text="✏️ Переименовать счёт", callback_data="rename_account"
        )
    )
    return builder.as_markup()


def get_account_type_menu():
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(
            text="💳 Карта", callback_data=f"account_type:{AccountType.CARD.value}"
        )
    )
    builder.add(
        InlineKeyboardButton(
            text="💵 Наличка", callback_data=f"account_type:{AccountType.CASH.value}"
        )
    )
    return builder.as_markup()


def get_accounts_menu(accounts: list[Account]):
    builder = InlineKeyboardBuilder()
    for account in accounts:
        builder.row(
            InlineKeyboardButton(
                text=f"{ACCOUNT_TYPE_EMOJI[account.type]} {account.name}",
                callback_data=f"account_action:{account.id}",
            )
        )
    builder.row(
        InlineKeyboardButton(
            text="📝 Редактировать счета", callback_data="edit_accounts"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="📜 История транзакций", callback_data="transactions_history"
        )
    )
    return builder.as_markup()


def get_account_action_menu(account_id: int):
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(
            text="💸 Расход",
            callback_data=f"action:{TransactionType.EXPENSE.value}:{account_id}",
        )
    )
    builder.add(
        InlineKeyboardButton(
            text="💰 Доход",
            callback_data=f"action:{TransactionType.INCOME.value}:{account_id}",
        )
    )
    builder.add(
        InlineKeyboardButton(
            text="🔄 Перевод",
            callback_data=f"action:{TransactionType.TRANSFER.value}:{account_id}",
        )
    )  # Почему enums? Строго и надежно
    builder.adjust(2, 1)
    return builder.as_markup()


def get_expense_categories_menu():
    builder = InlineKeyboardBuilder()
    for category in ExpenseCategory:
        builder.add(
            InlineKeyboardButton(
                text=EXPENSE_CATEGORY_LABELS[category.value],
                callback_data=f"expense_category:{category.value}",
            )
        )
    builder.adjust(2)
    builder.row(InlineKeyboardButton(text="⬅️ Назад", callback_data="back:action"))
    return builder.as_markup()


def get_income_categories_menu():
    builder = InlineKeyboardBuilder()
    for category in IncomeCategory:
        builder.add(
            InlineKeyboardButton(
                text=INCOME_CATEGORY_LABELS[category.value],
                callback_data=f"income_category:{category.value}",
            )
        )
    builder.adjust(2)
    builder.row(InlineKeyboardButton(text="⬅️ Назад", callback_data="back:action"))
    return builder.as_markup()


def get_skip_comment_menu(back_callback: str | None = None):
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="⏭ Пропустить",
            callback_data="skip_comment",
        )
    )
    if back_callback is not None:
        builder.row(
            InlineKeyboardButton(
                text="⬅️ Назад",
                callback_data=f"back:{back_callback}",
            )
        )
    return builder.as_markup()


def get_transfer_to_account_menu(accounts: list[Account], from_account_id: int):
    builder = InlineKeyboardBuilder()
    for account in accounts:
        if account.id == from_account_id:
            continue
        builder.row(
            InlineKeyboardButton(
                text=f"{ACCOUNT_TYPE_EMOJI[account.type]} {account.name}",
                callback_data=f"transfer_to:{account.id}",
            )
        )
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Назад",
            callback_data="back:action",
        )
    )
    return builder.as_markup()


def get_confirm_delete_menu(account_id: int):
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(text="✅ Да", callback_data=f"confirm_delete:{account_id}")
    )
    builder.add(InlineKeyboardButton(text="❌ Нет", callback_data="cancel_delete"))
    return builder.as_markup()


def get_history_mode_menu():
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="📄 Последнее N количество транзакции",
            callback_data="history_mode:latest",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="📅 Все транзакции за определённый день",
            callback_data="history_mode:date",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Назад",
            callback_data="back:history_account",
        )
    )
    return builder.as_markup()


def get_history_count_menu():
    builder = InlineKeyboardBuilder()
    for n in [10, 25, 50, 75, 100]:
        builder.add(
            InlineKeyboardButton(text=str(n), callback_data=f"history_count:{n}")
        )
    builder.adjust(3, 2)
    builder.row(
        InlineKeyboardButton(text="⬅️ Назад", callback_data="back:history_mode")
    )
    return builder.as_markup()


def get_transactions_actions_menu():
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="🗑 Удалить транзакцию", callback_data="delete_transaction"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="✏️ Редактировать транзакцию", callback_data="edit_transaction"
        )
    )
    return builder.as_markup()


def get_confirm_delete_transaction_menu():
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(text="✅ Да", callback_data="confirm_delete_transaction")
    )
    builder.add(
        InlineKeyboardButton(text="❌ Нет", callback_data="cancel_delete_transaction")
    )
    return builder.as_markup()


def get_edit_transaction_fields_menu():
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📁 Категорию", callback_data="edit_field:category")
    )
    builder.row(
        InlineKeyboardButton(text="🔄 Расход/доход", callback_data="edit_field:type")
    )
    builder.row(
        InlineKeyboardButton(text="💵 Сумму", callback_data="edit_field:amount")
    )
    builder.row(
        InlineKeyboardButton(text="📝 Комментарий", callback_data="edit_field:comment")
    )
    return builder.as_markup()


def get_summary_period_menu():
    builder = InlineKeyboardBuilder()
    for months in [1, 3, 6, 9, 12]:
        builder.add(
            InlineKeyboardButton(
                text=f"📅 {months} мес.",
                callback_data=f"summary_period:{months}",
            )
        )
    builder.adjust(3, 2)
    builder.row(
        InlineKeyboardButton(text="⬅️ Назад", callback_data="back:summary_account")
    )
    return builder.as_markup()


def get_back_menu(callback_data: str):
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="⬅️ Назад", callback_data=f"back:{callback_data}")
    )
    return builder.as_markup()


def get_accounts_selection_menu(
    accounts: list[Account],
    callback_prefix: str,
    exclude_account_id: int | None = None,
    include_all: bool = False,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for account in accounts:
        if exclude_account_id == account.id:
            continue
        callback_data = f"{callback_prefix}:{account.id}"
        builder.row(
            InlineKeyboardButton(
                text=f"{ACCOUNT_TYPE_EMOJI[account.type]} {account.name}",
                callback_data=callback_data,
            )
        )
    if include_all:
        builder.row(
            InlineKeyboardButton(
                text="🧾 Общий счёт",
                callback_data=f"{callback_prefix}:all",
            )
        )
    return builder.as_markup()
