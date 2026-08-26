class AppError(Exception):
    def __init__(self, status_code: int, code: str, message: str) -> None:
        self.status_code = status_code
        self.code = code
        self.message = message
        super().__init__(message)


class BadRequestError(AppError):
    def __init__(self, message: str = "Yêu cầu không hợp lệ") -> None:
        super().__init__(400, "BAD_REQUEST", message)


class UnauthorizedError(AppError):
    def __init__(self, message: str = "Không thể xác thực thông tin đăng nhập") -> None:
        super().__init__(401, "UNAUTHORIZED", message)


class ForbiddenError(AppError):
    def __init__(self, message: str = "Không đủ quyền truy cập") -> None:
        super().__init__(403, "FORBIDDEN", message)


class NotFoundError(AppError):
    def __init__(self, message: str = "Không tìm thấy tài nguyên") -> None:
        super().__init__(404, "NOT_FOUND", message)
