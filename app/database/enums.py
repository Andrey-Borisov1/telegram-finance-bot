from enum import Enum


class AccountType(str, Enum):
    CASH = "cash"
    CARD = "card"


class TransactionType(str, Enum):
    EXPENSE = "expense"
    INCOME = "income"
    TRANSFER = "transfer"


class ExpenseCategory(str, Enum):
    RESTAURANT = "ресторан"
    TRANSLATION = "перевод"
    SUPERMARKET = "супермаркет"
    FLOWERS = "цветы"
    CAFE = "кафе"
    FASTFOOD = "фастфуд"
    TRANSPORT = "транспорт"
    PHARMACY = "аптека"
    CLOTHES = "одежда"
    ENTERTAINMENT = "развлечение"
    REPAIR = "ремонт"
    HCS = "жкх"
    CONNECTION = "связь"
    TRIP = "путешествие"
    OTHERS = "прочее"


class IncomeCategory(str, Enum):
    SALARY = "зарплата"
    TRANSLATION = "перевод"
    REPLENISHMENT = "пополнение"
    INTEREST_AND_CASHBACK = "проценты и кэшбек"
    OTHERS = "прочее"


ACCOUNT_TYPE_EMOJI = {
    "card": "💳",
    "cash": "💵",
}

ACCOUNT_TYPE_LABELS = {
    "card": "Карта",
    "cash": "Наличка",
}

EXPENSE_CATEGORY_LABELS = {
    "ресторан": "🍽 Ресторан",
    "перевод": "↔️ Перевод",
    "супермаркет": "🛒 Супермаркет",
    "цветы": "💐 Цветы",
    "кафе": "☕ Кафе",
    "фастфуд": "🍔 Фастфуд",
    "транспорт": "🚕 Транспорт",
    "аптека": "💊 Аптека",
    "одежда": "👕 Одежда",
    "развлечение": "🎭 Развлечение",
    "ремонт": "🔨 Ремонт",
    "жкх": "🏠 ЖКХ",
    "связь": "📱 Связь",
    "путешествие": "✈️ Путешествие",
    "прочее": "📦 Прочее",
}


INCOME_CATEGORY_LABELS = {
    "зарплата": "💼 Зарплата",
    "перевод": "↔️ Перевод",
    "пополнение": "➕ Пополнение",
    "проценты и кэшбек": "💎 Проценты и кэшбек",
    "прочее": "📦 Прочее",
}
