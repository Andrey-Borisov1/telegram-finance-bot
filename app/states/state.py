from aiogram.fsm.state import State, StatesGroup


class AddAccount(StatesGroup):
    choosing_type = State()
    entering_name = State()
    entering_balance = State()


class AddExpense(StatesGroup):
    choosing_category = State()
    entering_amount = State()
    entering_comment = State()


class AddIncome(StatesGroup):
    choosing_category = State()
    entering_amount = State()
    entering_comment = State()


class AddTransfer(StatesGroup):
    choosing_to_account = State()
    entering_amount = State()
    entering_comment = State()


class DeleteAccount(StatesGroup):
    choosing_account = State()
    confirming = State()


class RenameAccount(StatesGroup):
    choosing_account = State()
    entering_new_name = State()


class TransactionsHistory(StatesGroup):
    choosing_account = State()
    choosing_mode = State()
    choosing_count = State()
    entering_date = State()
    viewing = State()
    deleting_number = State()
    confirming_delete = State()


class EditTransaction(StatesGroup):
    entering_number = State()
    choosing_field = State()
    entering_comment = State()
    choosing_new_category = State()
    entering_new_amount = State()
    choosing_new_category_after_type_change = State()


class Summary(StatesGroup):
    choosing_account = State()
    choosing_period = State()
