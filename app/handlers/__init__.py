from aiogram import Router

from app.handlers.accounts import router as accounts_router
from app.handlers.common import router as catch_all_router
from app.handlers.delete_account import router as delete_account_router
from app.handlers.history_transactions import router as history_transactions_router
from app.handlers.rename_account import router as rename_account_router
from app.handlers.start import router as start_router
from app.handlers.summary import router as summary_router
from app.handlers.transaction_delete import (
    router as delete_transactions_router,
)
from app.handlers.transaction_edit import (
    router as edit_transactions_router,
)
from app.handlers.transactions.transactions_action import (
    router as transactions_action_router,
)
from app.handlers.transactions.transactions_expense import (
    router as transactions_expense_router,
)
from app.handlers.transactions.transactions_income import (
    router as transactions_income_router,
)
from app.handlers.transactions.transactions_transfer import (
    router as transactions_transfer_router,
)

router = Router()

router.include_router(start_router)
router.include_router(accounts_router)
router.include_router(transactions_expense_router)
router.include_router(transactions_income_router)
router.include_router(transactions_transfer_router)
router.include_router(transactions_action_router)
router.include_router(delete_account_router)
router.include_router(rename_account_router)
router.include_router(history_transactions_router)
router.include_router(delete_transactions_router)
router.include_router(edit_transactions_router)
router.include_router(summary_router)
router.include_router(catch_all_router)
