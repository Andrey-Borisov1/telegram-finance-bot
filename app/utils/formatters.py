from app.database.enums import (
    ACCOUNT_TYPE_EMOJI,
    EXPENSE_CATEGORY_LABELS,
    INCOME_CATEGORY_LABELS,
    TransactionType,
)
from app.database.models import Account, Transaction


def format_transactions(
    transactions: list[Transaction],
    accounts_map: dict[int, Account],
    show_account_name: bool,
) -> str:
    if not transactions:
        return "Транзакций не найдено."
    lines = []
    for index, transaction in enumerate(transactions, start=1):
        account = accounts_map[transaction.account_id]
        emoji = ACCOUNT_TYPE_EMOJI[account.type]
        name = account.name
        comment = transaction.comment or "-"
        date_str = transaction.created_at.strftime("%d.%m.%Y %H:%M")
        amount_str = f"{transaction.amount:.2f} ₽"
        if show_account_name:
            account_prefix = f"{emoji} {name} | "
        else:
            account_prefix = ""
        if transaction.type == TransactionType.EXPENSE.value:
            type_label = "💸 Расход"
            line = f"{index}. {account_prefix}{type_label} | {EXPENSE_CATEGORY_LABELS[transaction.category]} | {amount_str} | {date_str} | Комментарий: {comment}"
        elif transaction.type == TransactionType.INCOME.value:
            type_label = "💰 Доход"
            line = f"{index}. {account_prefix}{type_label} | {INCOME_CATEGORY_LABELS[transaction.category]} | {amount_str} | {date_str} | Комментарий: {comment}"
        elif transaction.type == TransactionType.TRANSFER.value:
            to_account = accounts_map[transaction.to_account_id]
            line = f"{index}. 🔄 Перевод: {emoji} {name} → {ACCOUNT_TYPE_EMOJI[to_account.type]} {to_account.name} | {amount_str} | {date_str} | Комментарий: {comment}"
        lines.append(line)
    return "\n\n".join(lines)


def format_summary(data: dict, period: int) -> str:
    expense_rows = data["expense"]
    income_rows = data["income"]
    if not expense_rows and not income_rows:
        return "Нет данных за выбранный период."
    total_expense = sum(amount for _, amount in expense_rows)
    total_income = sum(amount for _, amount in income_rows)
    expense_lines = []
    if not expense_rows:
        expense_lines.append("Расходов за период не было.")
    else:
        expense_lines.append(f"💸 Расходы: {total_expense:.2f} ₽")
        for category, amount in expense_rows:
            percent = (amount / total_expense) * 100
            label = EXPENSE_CATEGORY_LABELS[category]
            expense_lines.append(f"{label}: {percent:.0f}% ({amount:.2f} ₽)")
    expense_text = "\n".join(expense_lines)
    income_lines = []
    if not income_rows:
        income_lines.append("Доходов за период не было.")
    else:
        income_lines.append(f"📈 Доходы: {total_income:.2f} ₽")
        for category, amount in income_rows:
            percent = (amount / total_income) * 100
            label = INCOME_CATEGORY_LABELS[category]
            income_lines.append(f"{label}: {percent:.0f}% ({amount:.2f} ₽)")
    income_text = "\n".join(income_lines)

    return f"📊 Сводка за {period} мес.\n" + expense_text + "\n\n" + income_text
