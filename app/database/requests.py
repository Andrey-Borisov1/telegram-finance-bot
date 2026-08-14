from datetime import date, datetime, timedelta

from sqlalchemy import delete, func, or_, select

from app.database.engine import async_session
from app.database.enums import TransactionType
from app.database.models import Account, Transaction, User


async def get_user(tg_id: int) -> User | None:
    async with async_session() as session:
        query = select(User).where(User.tg_id == tg_id)  # выбираем по условию

        result = await session.execute(query)

        user = result.scalar_one_or_none()  # только одно
        return user


async def add_user(
    tg_id: int, username: str | None, first_name: str, last_name: str | None
):
    async with async_session() as session:
        new_user = User(
            tg_id=tg_id, username=username, first_name=first_name, last_name=last_name
        )
        session.add(new_user)
        await session.commit()
        return new_user


async def get_user_accounts(user_id: int) -> list[Account]:
    async with async_session() as session:
        query = select(Account).where(Account.user_id == user_id)  # выбираем по условию

        result = await session.execute(query)

        return result.scalars().all()


async def add_account(user_id: int, type: str, name: str, balance: float) -> Account:
    async with async_session() as session:
        new_account = Account(user_id=user_id, type=type, name=name, balance=balance)
        session.add(new_account)
        await session.commit()
        return new_account


async def get_account_by_id(account_id: int) -> Account | None:
    async with async_session() as session:
        query = select(Account).where(Account.id == account_id)
        result = await session.execute(query)
        account = result.scalar_one_or_none()
        return account


async def add_transaction(
    user_id: int,
    account_id: int,
    transaction_type: str,
    amount: float,
    category: str | None = None,
    comment: str | None = None,
    to_account_id: int | None = None,
) -> Transaction:
    async with async_session() as session:
        new_transaction = Transaction(
            user_id=user_id,
            account_id=account_id,
            type=transaction_type,
            category=category,
            amount=amount,
            comment=comment,
            to_account_id=to_account_id,
        )
        session.add(new_transaction)
        query = select(Account).where(Account.id == account_id)
        result = await session.execute(query)
        account = (
            result.scalar_one()
        )  # Возвращает один объект если он пуст то вернет ошибку

        if transaction_type == TransactionType.EXPENSE.value:
            account.balance -= amount
        elif transaction_type == TransactionType.INCOME.value:
            account.balance += amount
        elif transaction_type == TransactionType.TRANSFER.value:
            query_transfer = select(Account).where(Account.id == to_account_id)
            result_transfer = await session.execute(query_transfer)
            to_account = result_transfer.scalar_one()
            account.balance -= amount
            to_account.balance += amount
        await session.commit()
        return new_transaction


async def get_account_transactions_count(account_id: int) -> int:
    async with async_session() as session:
        query = (
            select(func.count())
            .select_from(Transaction)
            .where(
                or_(
                    Transaction.account_id == account_id,
                    Transaction.to_account_id == account_id,
                )
            )
        )
        result = await session.execute(query)
        count = result.scalar_one()
        return count


async def delete_account(account_id: int) -> None:
    async with async_session() as session:
        query1 = delete(Transaction).where(
            or_(
                Transaction.account_id == account_id,
                Transaction.to_account_id == account_id,
            )
        )
        await session.execute(query1)
        query2 = delete(Account).where(Account.id == account_id)
        await session.execute(query2)
        await session.commit()


async def rename_account(account_id: int, new_name: str) -> None:
    async with async_session() as session:
        query = select(Account).where(Account.id == account_id)
        result = await session.execute(query)
        account = result.scalar_one()
        account.name = new_name
        await session.commit()


async def get_last_transactions(
    user_id: int, account_id: int | None, limit: int
) -> list[Transaction]:
    async with async_session() as session:
        if account_id is None:
            query = (
                select(Transaction)
                .where(Transaction.user_id == user_id)
                .order_by(Transaction.created_at.desc())
                .limit(limit)
            )
        else:
            query = (
                select(Transaction)
                .where(
                    Transaction.user_id == user_id,
                    or_(
                        Transaction.account_id == account_id,
                        Transaction.to_account_id == account_id,
                    ),
                )
                .order_by(Transaction.created_at.desc())
                .limit(limit)
            )
        result = await session.execute(query)
        return result.scalars().all()


async def get_transactions_by_date(
    user_id: int, account_id: int | None, date: date
) -> list[Transaction]:
    async with async_session() as session:
        if account_id is None:
            query = (
                select(Transaction)
                .where(
                    Transaction.user_id == user_id,
                    func.date(Transaction.created_at) == date,
                )
                .order_by(Transaction.created_at.desc())
            )
        else:
            query = (
                select(Transaction)
                .where(
                    Transaction.user_id == user_id,
                    func.date(Transaction.created_at) == date,
                    or_(
                        Transaction.account_id == account_id,
                        Transaction.to_account_id == account_id,
                    ),
                )
                .order_by(Transaction.created_at.desc())
            )
        result = await session.execute(query)
        return result.scalars().all()


async def delete_transaction(transaction_id: int) -> None:
    async with async_session() as session:
        query = select(Transaction).where(Transaction.id == transaction_id)
        result = await session.execute(query)
        transaction = result.scalar_one()
        account = await session.get(Account, transaction.account_id)
        amount = transaction.amount
        if transaction.type == TransactionType.EXPENSE.value:
            account.balance += amount
        elif transaction.type == TransactionType.INCOME.value:
            account.balance -= amount
        elif transaction.type == TransactionType.TRANSFER.value:
            account.balance += amount
            to_account = await session.get(Account, transaction.to_account_id)
            to_account.balance -= amount
        await session.execute(
            delete(Transaction).where(Transaction.id == transaction_id)
        )
        await session.commit()


async def get_transaction_by_id(transaction_id: int) -> Transaction | None:
    async with async_session() as session:
        query = select(Transaction).where(Transaction.id == transaction_id)
        result = await session.execute(query)
        transaction = result.scalar_one_or_none()
        return transaction


async def update_transaction_comment(
    transaction_id: int, new_comment: str | None
) -> None:
    async with async_session() as session:
        transaction = await session.get(Transaction, transaction_id)
        transaction.comment = new_comment
        await session.commit()


async def update_transaction_category(transaction_id: int, new_category: str) -> None:
    async with async_session() as session:
        transaction = await session.get(Transaction, transaction_id)
        transaction.category = new_category
        await session.commit()


async def update_transaction_amount(transaction_id: int, new_amount: float) -> None:
    async with async_session() as session:
        transaction = await session.get(Transaction, transaction_id)
        account = await session.get(Account, transaction.account_id)
        if transaction.type == TransactionType.EXPENSE.value:
            account.balance -= new_amount - transaction.amount
        elif transaction.type == TransactionType.INCOME.value:
            account.balance += new_amount - transaction.amount
        transaction.amount = new_amount
        await session.commit()


async def update_transaction_type_and_category(
    transaction_id: int, new_type: str, new_category: str
) -> None:
    async with async_session() as session:
        transaction = await session.get(Transaction, transaction_id)
        account = await session.get(Account, transaction.account_id)
        if transaction.type == TransactionType.EXPENSE.value:
            account.balance += transaction.amount
        elif transaction.type == TransactionType.INCOME.value:
            account.balance -= transaction.amount

        if new_type == TransactionType.EXPENSE.value:
            account.balance -= transaction.amount
        elif new_type == TransactionType.INCOME.value:
            account.balance += transaction.amount

        transaction.type = new_type
        transaction.category = new_category
        await session.commit()


async def get_summary_data(user_id: int, account_id: int | None, days: int) -> dict:
    from_date = datetime.now() - timedelta(
        days=days
    )  # timedelta для вычисления времени, будущее настоящее и тд.
    async with async_session() as session:
        expense_query = (
            select(Transaction.category, func.sum(Transaction.amount))
            .where(
                Transaction.user_id == user_id,
                Transaction.type == TransactionType.EXPENSE.value,
                Transaction.created_at >= from_date,
            )
            .group_by(Transaction.category)
            .order_by(func.sum(Transaction.amount).desc())
        )

        if account_id is not None:
            expense_query = expense_query.where(Transaction.account_id == account_id)

        result1 = await session.execute(expense_query)
        expense_rows = result1.all()
        income_query = (
            select(Transaction.category, func.sum(Transaction.amount))
            .where(
                Transaction.user_id == user_id,
                Transaction.type == TransactionType.INCOME.value,
                Transaction.created_at >= from_date,
            )
            .group_by(Transaction.category)
            .order_by(func.sum(Transaction.amount).desc())
        )
        if account_id is not None:
            income_query = income_query.where(Transaction.account_id == account_id)
        result2 = await session.execute(income_query)
        income_rows = result2.all()
        return {"expense": expense_rows, "income": income_rows}


async def account_name_exists(
    user_id: int, name: str, exclude_account_id: int | None = None
) -> bool:
    async with async_session() as session:
        query = select(Account).where(Account.user_id == user_id, Account.name == name)
        if exclude_account_id is not None:
            query = query.where(Account.id != exclude_account_id)
        result = await session.execute(query)
        result = result.scalar_one_or_none()
        return result is not None
