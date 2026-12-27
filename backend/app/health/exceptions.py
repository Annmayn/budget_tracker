from app.errors import AppError


class DatabaseUnavailableError(AppError):
    status_code = 503
    detail = "Database unavailable"
