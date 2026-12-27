from app.errors import AppError


class CategoryNotFoundError(AppError):
    status_code = 404
    detail = "Category not found"


class CategoriesChangedError(AppError):
    """The new order is not for the categories the space has now."""

    status_code = 409
    detail = "The categories have changed. Reload and try again."
