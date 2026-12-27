from app.errors import AppError


class EmailTakenError(AppError):
    status_code = 409
    detail = "Email already registered"


class WrongCredentialsError(AppError):
    status_code = 401
    detail = "Wrong email or password"


class NotLoggedInError(AppError):
    status_code = 401
    detail = "Not logged in"
