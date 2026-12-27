from app.errors import AppError


class SpaceNotFoundError(AppError):
    """Also for a space the user is not a member of, so it does not reveal which exist."""

    status_code = 404
    detail = "Space not found"
