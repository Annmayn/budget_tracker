from app.errors import AppError


class TransactionNotFoundError(AppError):
    status_code = 404
    detail = "Transaction not found"


class FractionNotAllowedError(AppError):
    status_code = 422
    detail = "Amounts in this currency cannot have decimals"
