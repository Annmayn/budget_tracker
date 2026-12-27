from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


def handle_validation_error(
    request: Request, error: RequestValidationError
) -> JSONResponse:
    # The default handler repeats the submitted input, which can be a password.
    detail = [
        {key: item[key] for key in ("type", "loc", "msg")} for item in error.errors()
    ]
    return JSONResponse({"detail": detail}, status_code=422)
