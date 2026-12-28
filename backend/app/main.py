from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from app.auth.routes import router as auth_router
from app.categories.routes import router as categories_router
from app.errors import handle_validation_error
from app.health.routes import router as health_router
from app.spaces.routes import router as spaces_router
from app.transactions.routes import router as transactions_router

app = FastAPI()
app.add_exception_handler(RequestValidationError, handle_validation_error)
app.include_router(auth_router, prefix="/api/v1")
app.include_router(categories_router, prefix="/api/v1")
app.include_router(health_router, prefix="/api/v1")
app.include_router(spaces_router, prefix="/api/v1")
app.include_router(transactions_router, prefix="/api/v1")
