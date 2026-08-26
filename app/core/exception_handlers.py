from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.exceptions import AppError

_PYDANTIC_TYPE_MESSAGES = {
    "missing": "Trường bắt buộc",
    "string_too_short": "Chuỗi quá ngắn",
    "string_too_long": "Chuỗi quá dài",
    "string_type": "Giá trị phải là chuỗi",
    "int_parsing": "Giá trị phải là số nguyên hợp lệ",
    "int_type": "Giá trị phải là số nguyên",
    "bool_parsing": "Giá trị phải là boolean",
    "bool_type": "Giá trị phải là boolean",
    "float_parsing": "Giá trị phải là số hợp lệ",
    "greater_than_equal": "Giá trị phải lớn hơn hoặc bằng mức tối thiểu",
    "less_than_equal": "Giá trị phải nhỏ hơn hoặc bằng mức tối đa",
    "value_error": "Giá trị không hợp lệ",
    "enum": "Giá trị không nằm trong danh sách cho phép",
    "literal_error": "Giá trị không hợp lệ",
    "uuid_parsing": "Giá trị UUID không hợp lệ",
    "datetime_parsing": "Giá trị ngày giờ không hợp lệ",
    "date_parsing": "Giá trị ngày không hợp lệ",
    "json_invalid": "JSON không hợp lệ",
    "json_type": "Giá trị JSON không hợp lệ",
    "list_type": "Giá trị phải là danh sách",
    "dict_type": "Giá trị phải là đối tượng",
    "email": "Email không hợp lệ",
}


def _error_body(code: str, message: str, details: list | None = None) -> dict:
    body: dict = {"error": {"code": code, "message": message}}
    if details is not None:
        body["error"]["details"] = details
    return body


def _translate_validation_errors(errors: list[dict]) -> list[dict]:
    translated: list[dict] = []
    for error in errors:
        item = dict(error)
        error_type = str(item.get("type", ""))
        base_type = error_type.split("[", 1)[0]
        if error_type in _PYDANTIC_TYPE_MESSAGES:
            item["msg"] = _PYDANTIC_TYPE_MESSAGES[error_type]
        elif base_type in _PYDANTIC_TYPE_MESSAGES:
            item["msg"] = _PYDANTIC_TYPE_MESSAGES[base_type]
        elif "email" in error_type:
            item["msg"] = _PYDANTIC_TYPE_MESSAGES["email"]
        translated.append(item)
    return translated


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def app_error_handler(_request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=_error_body(exc.code, exc.message),
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(
        _request: Request, exc: StarletteHTTPException
    ) -> JSONResponse:
        code = {
            400: "BAD_REQUEST",
            401: "UNAUTHORIZED",
            403: "FORBIDDEN",
            404: "NOT_FOUND",
            422: "VALIDATION_ERROR",
        }.get(exc.status_code, "HTTP_ERROR")
        detail = exc.detail if isinstance(exc.detail, str) else str(exc.detail)
        return JSONResponse(
            status_code=exc.status_code,
            content=_error_body(code, detail),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        _request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content=_error_body(
                "VALIDATION_ERROR",
                "Dữ liệu yêu cầu không hợp lệ",
                details=_translate_validation_errors(exc.errors()),
            ),
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(_request: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content=_error_body("BAD_REQUEST", "Đã xảy ra lỗi không mong muốn"),
        )
