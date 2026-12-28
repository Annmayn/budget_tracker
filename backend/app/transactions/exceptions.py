from app.errors import AppError


class FractionNotAllowedError(AppError):
    status_code = 422
    detail = "Amounts in this currency cannot have decimals"
