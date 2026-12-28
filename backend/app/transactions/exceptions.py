from app.errors import AppError


class TransactionNotFoundError(AppError):
    status_code = 404
    detail = "Transaction not found"
