"""Sinh file test_cases.xlsx bao phủ toàn bộ API của dự án."""

from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

HEADERS = [
    "Test Case ID",
    "Module",
    "Test Scenario",
    "Test Steps",
    "Test Data",
    "Expected Result",
    "Status",
]

STATUS_FILLS = {
    "Passed": PatternFill("solid", fgColor="C6EFCE"),
    "Failed": PatternFill("solid", fgColor="FFC7CE"),
    "Blocked": PatternFill("solid", fgColor="FFEB9C"),
    "Not Executed": PatternFill("solid", fgColor="DDEBF7"),
}

COLUMN_WIDTHS = {
    "A": 16,
    "B": 14,
    "C": 42,
    "D": 58,
    "E": 46,
    "F": 52,
    "G": 16,
}

WRAP_COLUMNS = {3, 4, 5, 6}  # C–F: Scenario, Steps, Data, Expected


def steps(*lines: str) -> str:
    return "\n".join(f"{index}. {line}" for index, line in enumerate(lines, start=1))


# Status mặc định: chưa chạy. Có thể đổi thành Passed / Failed / Blocked.
DEFAULT_STATUS = "Not Executed"

TEST_CASES: list[tuple[str, str, str, str, str, str, str]] = [
    # --- Auth ---
    (
        "AUTH-001",
        "Auth",
        "Đăng ký tài khoản mới thành công",
        steps(
            "POST /auth/register với email chưa tồn tại, full_name hợp lệ, password ≥ 8 ký tự",
            "Kiểm tra HTTP status và body UserResponse",
        ),
        "email: new.user@example.com\nfull_name: Nguyen Van A\npassword: Password1",
        "HTTP 201. Body gồm id, email, full_name, role=USER, is_active=true, created_at. Không trả password.",
        DEFAULT_STATUS,
    ),
    (
        "AUTH-002",
        "Auth",
        "Đăng ký thất bại khi email đã tồn tại",
        steps(
            "Đăng ký user với email unique@example.com thành công",
            "POST /auth/register lần nữa với cùng email",
        ),
        "email: unique@example.com\nfull_name: Duplicate User\npassword: Password1",
        "HTTP 400. error.code=BAD_REQUEST, message='Email đã được đăng ký'.",
        DEFAULT_STATUS,
    ),
    (
        "AUTH-003",
        "Auth",
        "Đăng ký thất bại khi password ngắn hơn 8 ký tự",
        steps("POST /auth/register với password chỉ 7 ký tự"),
        "email: short.pass@example.com\nfull_name: Short Pass\npassword: Pass123",
        "HTTP 422 VALIDATION_ERROR. Chi tiết lỗi trường password (min_length=8).",
        DEFAULT_STATUS,
    ),
    (
        "AUTH-004",
        "Auth",
        "Đăng ký thất bại khi email không hợp lệ",
        steps("POST /auth/register với email sai định dạng"),
        "email: not-an-email\nfull_name: Invalid Email\npassword: Password1",
        "HTTP 422 VALIDATION_ERROR. Thông báo email không hợp lệ.",
        DEFAULT_STATUS,
    ),
    (
        "AUTH-005",
        "Auth",
        "Đăng nhập thành công và nhận JWT",
        steps(
            "Đăng ký hoặc dùng tài khoản active đã có",
            "POST /auth/login với email và password đúng",
        ),
        "email: user@example.com\npassword: Password1",
        "HTTP 200. Body có access_token, refresh_token, token_type=bearer.",
        DEFAULT_STATUS,
    ),
    (
        "AUTH-006",
        "Auth",
        "Đăng nhập thất bại khi sai mật khẩu",
        steps("POST /auth/login với email đúng, password sai"),
        "email: user@example.com\npassword: WrongPass1",
        "HTTP 401 UNAUTHORIZED. message='Email hoặc mật khẩu không đúng'.",
        DEFAULT_STATUS,
    ),
    (
        "AUTH-007",
        "Auth",
        "Đăng nhập thất bại khi email không tồn tại",
        steps("POST /auth/login với email chưa đăng ký"),
        "email: missing@example.com\npassword: Password1",
        "HTTP 401 UNAUTHORIZED. message='Email hoặc mật khẩu không đúng' (không lộ user tồn tại hay không).",
        DEFAULT_STATUS,
    ),
    (
        "AUTH-008",
        "Auth",
        "Đăng nhập thất bại khi tài khoản bị vô hiệu hóa",
        steps(
            "Chuẩn bị user is_active=false trong DB",
            "POST /auth/login với credential đúng của user đó",
        ),
        "email: inactive@example.com\npassword: Password1\nis_active: false",
        "HTTP 401 UNAUTHORIZED. message='Tài khoản đã bị vô hiệu hóa'.",
        DEFAULT_STATUS,
    ),
    (
        "AUTH-009",
        "Auth",
        "Làm mới token thành công bằng refresh token",
        steps(
            "POST /auth/login để lấy refresh_token",
            "POST /auth/refresh với refresh_token hợp lệ",
        ),
        "refresh_token: <refresh JWT từ login>",
        "HTTP 200. Trả cặp access_token và refresh_token mới, token_type=bearer.",
        DEFAULT_STATUS,
    ),
    (
        "AUTH-010",
        "Auth",
        "Refresh thất bại khi dùng access token thay refresh token",
        steps(
            "Lấy access_token từ login",
            "POST /auth/refresh với access_token",
        ),
        "refresh_token: <access JWT>",
        "HTTP 401. message='Loại token không hợp lệ'.",
        DEFAULT_STATUS,
    ),
    (
        "AUTH-011",
        "Auth",
        "Refresh thất bại khi token giả / sai chữ ký",
        steps("POST /auth/refresh với chuỗi JWT không hợp lệ"),
        "refresh_token: invalid.jwt.token",
        "HTTP 401. message='Refresh token không hợp lệ'.",
        DEFAULT_STATUS,
    ),
    (
        "AUTH-012",
        "Auth",
        "Access token hết hạn không gọi được API bảo vệ",
        steps(
            "Tạo access token đã hết hạn (exp trong quá khứ) hoặc chờ ACCESS_TOKEN_EXPIRE_MINUTES",
            "GET /users/me với Authorization: Bearer <expired access token>",
        ),
        "Header: Authorization Bearer <expired access JWT>\nACCESS_TOKEN_EXPIRE_MINUTES theo .env",
        "HTTP 401 UNAUTHORIZED. Không trả hồ sơ người dùng.",
        DEFAULT_STATUS,
    ),
    (
        "AUTH-013",
        "Auth",
        "Refresh token hết hạn không cấp token mới",
        steps(
            "Tạo refresh token đã hết hạn (exp trong quá khứ)",
            "POST /auth/refresh với token đó",
        ),
        "refresh_token: <expired refresh JWT>\nREFRESH_TOKEN_EXPIRE_DAYS theo .env",
        "HTTP 401. message='Refresh token không hợp lệ'.",
        DEFAULT_STATUS,
    ),
    (
        "AUTH-014",
        "Auth",
        "Gọi API bảo vệ khi không gửi Bearer token",
        steps("GET /users/me không có header Authorization"),
        "Không gửi token",
        "HTTP 401 (OAuth2). Không xác thực được.",
        DEFAULT_STATUS,
    ),
    (
        "AUTH-015",
        "Auth",
        "Gọi API bảo vệ khi gửi refresh token vào Authorization",
        steps(
            "Login lấy refresh_token",
            "GET /users/me với Authorization Bearer <refresh_token>",
        ),
        "Authorization: Bearer <refresh JWT>",
        "HTTP 401. message='Loại token không hợp lệ'.",
        DEFAULT_STATUS,
    ),
    # --- User ---
    (
        "USER-001",
        "User",
        "Lấy hồ sơ người dùng hiện tại (profile)",
        steps(
            "Login user thường, lấy access_token",
            "GET /users/me với Bearer token",
        ),
        "Authorization: Bearer <access_token>",
        "HTTP 200. UserResponse khớp user đăng nhập: id, email, full_name, role, is_active, created_at.",
        DEFAULT_STATUS,
    ),
    (
        "USER-002",
        "User",
        "Profile thất bại khi token thiếu hoặc sai",
        steps("GET /users/me với token rỗng hoặc sai"),
        "Authorization: Bearer abc",
        "HTTP 401 UNAUTHORIZED.",
        DEFAULT_STATUS,
    ),
    (
        "USER-003",
        "User",
        "Admin lấy danh sách users thành công (RBAC 200)",
        steps(
            "Login tài khoản role=ADMIN",
            "GET /users",
        ),
        "Authorization: Bearer <admin access_token>\nQuery mặc định: limit=50, offset=0",
        "HTTP 200. Mảng UserResponse. Admin được phép truy cập.",
        DEFAULT_STATUS,
    ),
    (
        "USER-004",
        "User",
        "User thường không được list users (RBAC 403)",
        steps(
            "Login tài khoản role=USER",
            "GET /users",
        ),
        "Authorization: Bearer <user access_token>",
        "HTTP 403 FORBIDDEN. message='Không đủ quyền truy cập'.",
        DEFAULT_STATUS,
    ),
    (
        "USER-005",
        "User",
        "Admin lọc danh sách users theo search, role, is_active",
        steps(
            "Login ADMIN",
            "GET /users?search=nguyen&role=USER&is_active=true&limit=10&offset=0",
        ),
        "search: nguyen\nrole: USER\nis_active: true\nlimit: 10\noffset: 0",
        "HTTP 200. Kết quả chỉ gồm user khớp email/họ tên, role=USER, is_active=true. Số phần tử ≤ 10.",
        DEFAULT_STATUS,
    ),
    (
        "USER-006",
        "User",
        "Admin phân trang list users: limit/offset",
        steps(
            "GET /users?limit=2&offset=0 với token ADMIN",
            "GET /users?limit=2&offset=2 với cùng token",
        ),
        "limit: 2\noffset: 0 rồi 2",
        "HTTP 200. Hai trang trả tập user khác nhau (nếu DB có ≥ 4 user). Không trùng id giữa hai trang.",
        DEFAULT_STATUS,
    ),
    (
        "USER-007",
        "User",
        "List users từ chối khi limit vượt max",
        steps("GET /users?limit=101 với token ADMIN"),
        "limit: 101 (max cho phép = 100)",
        "HTTP 422 VALIDATION_ERROR (le=100).",
        DEFAULT_STATUS,
    ),
    (
        "USER-008",
        "User",
        "User inactive không lấy được profile",
        steps(
            "Login user rồi vô hiệu hóa is_active=false trên DB",
            "GET /users/me với access_token cũ",
        ),
        "Authorization: Bearer <token của user inactive>",
        "HTTP 403. message='Tài khoản đã bị vô hiệu hóa'.",
        DEFAULT_STATUS,
    ),
    # --- Project ---
    (
        "PROJ-001",
        "Project",
        "Tạo dự án thành công — người tạo là OWNER",
        steps(
            "Login user A",
            "POST /projects với name và description",
            "GET /projects/{id}/members",
        ),
        "name: Website Redesign\ndescription: Sprint 1\nAuthorization: Bearer <user A>",
        "HTTP 201. ProjectResponse có id, name, owner_id=A. Thành viên gồm A với role=OWNER.",
        DEFAULT_STATUS,
    ),
    (
        "PROJ-002",
        "Project",
        "Tạo dự án thất bại khi thiếu name",
        steps("POST /projects với body không có name"),
        "description: Missing name",
        "HTTP 422 VALIDATION_ERROR. Trường name bắt buộc.",
        DEFAULT_STATUS,
    ),
    (
        "PROJ-003",
        "Project",
        "Danh sách dự án chỉ gồm project user đang tham gia",
        steps(
            "User A tạo project P1; User B tạo project P2; A không là member P2",
            "Login A, GET /projects",
        ),
        "User A token; P1 thuộc A; P2 thuộc B",
        "HTTP 200. Danh sách chứa P1, không chứa P2.",
        DEFAULT_STATUS,
    ),
    (
        "PROJ-004",
        "Project",
        "Thành viên xem chi tiết dự án",
        steps(
            "Owner thêm user B vào project (MEMBER)",
            "Login B, GET /projects/{project_id}",
        ),
        "project_id: <P>\nAuthorization: Bearer <member B>",
        "HTTP 200. Trả ProjectResponse của P.",
        DEFAULT_STATUS,
    ),
    (
        "PROJ-005",
        "Project",
        "Người ngoài dự án không xem được chi tiết (RBAC member)",
        steps("Login user C không thuộc project, GET /projects/{project_id}"),
        "project_id: <P>\nAuthorization: Bearer <user C>",
        "HTTP 403. message='Bạn không phải thành viên của dự án'.",
        DEFAULT_STATUS,
    ),
    (
        "PROJ-006",
        "Project",
        "Xem dự án không tồn tại",
        steps("GET /projects/999999 với token hợp lệ"),
        "project_id: 999999",
        "HTTP 404. message='Không tìm thấy dự án'.",
        DEFAULT_STATUS,
    ),
    (
        "PROJ-007",
        "Project",
        "OWNER cập nhật dự án thành công (CRUD update)",
        steps("Login owner, PATCH /projects/{id} đổi name và description"),
        "name: New Name\ndescription: Updated",
        "HTTP 200. name và description được cập nhật.",
        DEFAULT_STATUS,
    ),
    (
        "PROJ-008",
        "Project",
        "MEMBER không được cập nhật dự án (RBAC Owner)",
        steps("Login member, PATCH /projects/{id}"),
        "name: Hacked Name\nAuthorization: Bearer <MEMBER>",
        "HTTP 403. message='Yêu cầu quyền chủ sở hữu dự án'.",
        DEFAULT_STATUS,
    ),
    (
        "PROJ-009",
        "Project",
        "OWNER xóa dự án thành công (CRUD delete)",
        steps(
            "Login owner, DELETE /projects/{id}",
            "GET /projects/{id} sau khi xóa",
        ),
        "project_id: <P>\nAuthorization: Bearer <OWNER>",
        "DELETE trả HTTP 204. GET sau đó HTTP 404 Không tìm thấy dự án.",
        DEFAULT_STATUS,
    ),
    (
        "PROJ-010",
        "Project",
        "MEMBER không được xóa dự án (RBAC Owner)",
        steps("Login member, DELETE /projects/{id}"),
        "Authorization: Bearer <MEMBER>",
        "HTTP 403. message='Yêu cầu quyền chủ sở hữu dự án'. Project vẫn tồn tại.",
        DEFAULT_STATUS,
    ),
    (
        "PROJ-011",
        "Project",
        "OWNER thêm thành viên mới vào dự án",
        steps(
            "Login owner",
            "POST /projects/{id}/members với user_id của user active chưa là member",
        ),
        "user_id: <B>\nrole: MEMBER (mặc định)",
        "HTTP 201. ProjectMemberResponse: project_id, user_id=B, role=MEMBER, joined_at.",
        DEFAULT_STATUS,
    ),
    (
        "PROJ-012",
        "Project",
        "Không thêm trùng thành viên (Unique Member)",
        steps(
            "POST /projects/{id}/members thêm user B thành công",
            "POST lần nữa cùng user_id=B",
        ),
        "user_id: <B>\nrole: MEMBER",
        "Lần 2: HTTP 400. message='Người dùng đã là thành viên của dự án'.",
        DEFAULT_STATUS,
    ),
    (
        "PROJ-013",
        "Project",
        "Không thêm user không tồn tại vào dự án",
        steps("POST /projects/{id}/members với user_id không có trong DB"),
        "user_id: 999999",
        "HTTP 404. message='Không tìm thấy người dùng'.",
        DEFAULT_STATUS,
    ),
    (
        "PROJ-014",
        "Project",
        "Không thêm user đã bị vô hiệu hóa",
        steps("POST /projects/{id}/members với user_id của tài khoản is_active=false"),
        "user_id: <inactive user>",
        "HTTP 400. message='Không thể thêm người dùng đã bị vô hiệu hóa'.",
        DEFAULT_STATUS,
    ),
    (
        "PROJ-015",
        "Project",
        "MEMBER không được thêm thành viên (RBAC Owner)",
        steps("Login member, POST /projects/{id}/members"),
        "user_id: <C>\nAuthorization: Bearer <MEMBER>",
        "HTTP 403. message='Yêu cầu quyền chủ sở hữu dự án'.",
        DEFAULT_STATUS,
    ),
    (
        "PROJ-016",
        "Project",
        "OWNER xóa member khỏi dự án",
        steps(
            "Thêm user B là MEMBER",
            "DELETE /projects/{id}/members/{B}",
            "GET /projects/{id}/members",
        ),
        "user_id: <B>",
        "HTTP 204. Danh sách members không còn user B.",
        DEFAULT_STATUS,
    ),
    (
        "PROJ-017",
        "Project",
        "Không xóa chủ sở hữu cuối cùng của dự án",
        steps(
            "Project chỉ có 1 OWNER (người tạo)",
            "DELETE /projects/{id}/members/{owner_id}",
        ),
        "user_id: <owner>",
        "HTTP 400. message='Không thể xóa chủ sở hữu cuối cùng của dự án'.",
        DEFAULT_STATUS,
    ),
    (
        "PROJ-018",
        "Project",
        "Xóa thành viên không thuộc dự án",
        steps("DELETE /projects/{id}/members/{user_id} với user chưa join"),
        "user_id: <C không phải member>",
        "HTTP 404. message='Không tìm thấy thành viên dự án'.",
        DEFAULT_STATUS,
    ),
    (
        "PROJ-019",
        "Project",
        "Thành viên xem danh sách members",
        steps("Login member, GET /projects/{id}/members"),
        "Authorization: Bearer <MEMBER>",
        "HTTP 200. Mảng ProjectMemberResponse gồm OWNER và các MEMBER.",
        DEFAULT_STATUS,
    ),
    (
        "PROJ-020",
        "Project",
        "Người ngoài không xem được members",
        steps("Login user không thuộc project, GET /projects/{id}/members"),
        "Authorization: Bearer <non-member>",
        "HTTP 403. message='Bạn không phải thành viên của dự án'.",
        DEFAULT_STATUS,
    ),
    # --- Task ---
    (
        "TASK-001",
        "Task",
        "Thành viên tạo task thành công (CRUD create)",
        steps(
            "Login member hoặc owner của project",
            "POST /projects/{project_id}/tasks với title hợp lệ, không gán assignee",
        ),
        "title: Implement login\ndescription: JWT flow\nstatus: TODO\npriority: MEDIUM",
        "HTTP 201. TaskResponse: id, project_id, title, status=TODO, priority=MEDIUM, assignee_id=null.",
        DEFAULT_STATUS,
    ),
    (
        "TASK-002",
        "Task",
        "Tạo task thất bại khi thiếu title",
        steps("POST /projects/{project_id}/tasks không có title"),
        "description: No title",
        "HTTP 422 VALIDATION_ERROR. Trường title bắt buộc.",
        DEFAULT_STATUS,
    ),
    (
        "TASK-003",
        "Task",
        "Người ngoài project không tạo được task",
        steps("Login non-member, POST /projects/{project_id}/tasks"),
        "title: Intruder task",
        "HTTP 403. message='Bạn không phải thành viên của dự án'.",
        DEFAULT_STATUS,
    ),
    (
        "TASK-004",
        "Task",
        "Assignee Validation: gán task cho thành viên dự án",
        steps(
            "Thêm user B là MEMBER",
            "POST /projects/{id}/tasks với assignee_id=B",
        ),
        "title: Assigned task\nassignee_id: <B member>",
        "HTTP 201. assignee_id = B.",
        DEFAULT_STATUS,
    ),
    (
        "TASK-005",
        "Task",
        "Assignee Validation: không gán task cho user ngoài dự án",
        steps("POST /projects/{id}/tasks với assignee_id của user không phải member"),
        "title: Bad assignee\nassignee_id: <user C non-member>",
        "HTTP 400. message='Người được giao việc phải là thành viên dự án'.",
        DEFAULT_STATUS,
    ),
    (
        "TASK-006",
        "Task",
        "Lấy chi tiết task (CRUD read)",
        steps("Login member, GET /tasks/{task_id}"),
        "task_id: <T>\nAuthorization: Bearer <member>",
        "HTTP 200. TaskResponse khớp task T.",
        DEFAULT_STATUS,
    ),
    (
        "TASK-007",
        "Task",
        "Non-member không xem được task",
        steps("Login user không thuộc project của task, GET /tasks/{task_id}"),
        "task_id: <T>",
        "HTTP 403. Không đủ quyền thành viên dự án.",
        DEFAULT_STATUS,
    ),
    (
        "TASK-008",
        "Task",
        "OWNER cập nhật mọi trường task (CRUD update)",
        steps("Login OWNER, PATCH /tasks/{task_id} đổi title, status, priority, assignee_id"),
        "title: Updated title\nstatus: IN_PROGRESS\npriority: HIGH\nassignee_id: <member B>",
        "HTTP 200. Các trường được cập nhật đúng.",
        DEFAULT_STATUS,
    ),
    (
        "TASK-009",
        "Task",
        "Assignee chỉ được cập nhật status",
        steps(
            "Task gán cho member B",
            "Login B, PATCH /tasks/{id} chỉ gửi status=DONE",
        ),
        "status: DONE\nAuthorization: Bearer <assignee B>",
        "HTTP 200. status=DONE. Các trường khác không đổi.",
        DEFAULT_STATUS,
    ),
    (
        "TASK-010",
        "Task",
        "Assignee không được sửa title / priority",
        steps("Login assignee, PATCH /tasks/{id} với title hoặc priority"),
        "title: Should fail",
        "HTTP 403. message='Không đủ quyền để cập nhật công việc này'.",
        DEFAULT_STATUS,
    ),
    (
        "TASK-011",
        "Task",
        "Member không phải owner/assignee không cập nhật được task",
        steps("Login member C không phải assignee, PATCH /tasks/{id} status=DONE"),
        "status: DONE\nAuthorization: Bearer <member C>",
        "HTTP 403. message='Không đủ quyền để cập nhật công việc này'.",
        DEFAULT_STATUS,
    ),
    (
        "TASK-012",
        "Task",
        "OWNER đổi assignee sang user ngoài project — bị từ chối",
        steps("Login OWNER, PATCH /tasks/{id} assignee_id=<non-member>"),
        "assignee_id: <user ngoài project>",
        "HTTP 400. message='Người được giao việc phải là thành viên dự án'.",
        DEFAULT_STATUS,
    ),
    (
        "TASK-013",
        "Task",
        "OWNER xóa task thành công (CRUD delete)",
        steps(
            "Login OWNER, DELETE /tasks/{task_id}",
            "GET /tasks/{task_id}",
        ),
        "task_id: <T>\nAuthorization: Bearer <OWNER>",
        "DELETE: HTTP 204. GET sau đó không còn task (404 hoặc lỗi tương ứng).",
        DEFAULT_STATUS,
    ),
    (
        "TASK-014",
        "Task",
        "MEMBER không được xóa task",
        steps("Login MEMBER (kể cả assignee), DELETE /tasks/{task_id}"),
        "Authorization: Bearer <MEMBER>",
        "HTTP 403. message='Chỉ chủ sở hữu dự án mới được xóa công việc'.",
        DEFAULT_STATUS,
    ),
    (
        "TASK-015",
        "Task",
        "Filter task theo status",
        steps(
            "Tạo ít nhất 1 task TODO và 1 task DONE trong cùng project",
            "GET /projects/{id}/tasks?status=DONE",
        ),
        "status: DONE",
        "HTTP 200. Tất cả phần tử có status=DONE. Không lẫn TODO/IN_PROGRESS.",
        DEFAULT_STATUS,
    ),
    (
        "TASK-016",
        "Task",
        "Filter task theo priority và assignee_id",
        steps("GET /projects/{id}/tasks?priority=HIGH&assignee_id={B}"),
        "priority: HIGH\nassignee_id: <B>",
        "HTTP 200. Mọi task có priority=HIGH và assignee_id=B.",
        DEFAULT_STATUS,
    ),
    (
        "TASK-017",
        "Task",
        "Tìm kiếm task theo title (search)",
        steps(
            "Tạo task title chứa 'Login' và task khác không chứa",
            "GET /projects/{id}/tasks?search=Login",
        ),
        "search: Login",
        "HTTP 200. Chỉ task có title like %Login%.",
        DEFAULT_STATUS,
    ),
    (
        "TASK-018",
        "Task",
        "Pagination: limit và offset danh sách task",
        steps(
            "Tạo ≥ 3 task trong project",
            "GET /projects/{id}/tasks?limit=2&offset=0",
            "GET /projects/{id}/tasks?limit=2&offset=2",
        ),
        "limit: 2\noffset: 0 và 2",
        "HTTP 200. Trang 1 tối đa 2 task; trang 2 các id khác trang 1. limit>100 bị 422.",
        DEFAULT_STATUS,
    ),
    (
        "TASK-019",
        "Task",
        "Non-member không list được tasks của project",
        steps("Login non-member, GET /projects/{id}/tasks"),
        "Authorization: Bearer <non-member>",
        "HTTP 403. message='Bạn không phải thành viên của dự án'.",
        DEFAULT_STATUS,
    ),
    (
        "TASK-020",
        "Task",
        "Thành viên thêm comment cho task",
        steps("POST /tasks/{task_id}/comments với content hợp lệ"),
        "content: Please review this task",
        "HTTP 201. CommentResponse: id, task_id, author_id=user hiện tại, content, created_at.",
        DEFAULT_STATUS,
    ),
    (
        "TASK-021",
        "Task",
        "Comment thất bại khi content rỗng",
        steps("POST /tasks/{task_id}/comments với content=''"),
        "content: (empty)",
        "HTTP 422 VALIDATION_ERROR (min_length=1).",
        DEFAULT_STATUS,
    ),
    (
        "TASK-022",
        "Task",
        "Thành viên upload attachment hợp lệ",
        steps(
            "POST /tasks/{task_id}/attachments multipart/form-data field file",
            "File nhỏ hơn MAX_UPLOAD_BYTES (10MB)",
        ),
        "file: note.txt (nội dung không rỗng)",
        "HTTP 201. AttachmentResponse gồm original_filename, stored_filename, file_path, uploader_id.",
        DEFAULT_STATUS,
    ),
    (
        "TASK-023",
        "Task",
        "Upload file rỗng bị từ chối",
        steps("POST /tasks/{task_id}/attachments với file 0 byte"),
        "file: empty.txt (0 bytes)",
        "HTTP 400. message='Tệp tải lên đang trống'.",
        DEFAULT_STATUS,
    ),
]


def build_workbook(output_path: Path) -> None:
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Test Cases"

    header_fill = PatternFill("solid", fgColor="1F4E79")
    header_font = Font(name="Calibri", bold=True, color="FFFFFF", size=11)
    header_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
    body_font = Font(name="Calibri", size=11)
    wrap_align = Alignment(horizontal="left", vertical="top", wrap_text=True)
    center_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
    thin = Border(
        left=Side(style="thin", color="B0B0B0"),
        right=Side(style="thin", color="B0B0B0"),
        top=Side(style="thin", color="B0B0B0"),
        bottom=Side(style="thin", color="B0B0B0"),
    )
    alt_fill = PatternFill("solid", fgColor="F2F2F2")

    for col_index, header in enumerate(HEADERS, start=1):
        cell = sheet.cell(row=1, column=col_index, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = header_align
        cell.border = thin

    sheet.row_dimensions[1].height = 24
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = f"A1:G{len(TEST_CASES) + 1}"

    for row_index, case in enumerate(TEST_CASES, start=2):
        for col_index, value in enumerate(case, start=1):
            cell = sheet.cell(row=row_index, column=col_index, value=value)
            cell.font = body_font
            cell.border = thin
            if col_index in WRAP_COLUMNS:
                cell.alignment = wrap_align
            else:
                cell.alignment = center_align

            if col_index == 7:
                fill = STATUS_FILLS.get(str(value), STATUS_FILLS["Not Executed"])
                cell.fill = fill
            elif row_index % 2 == 0:
                cell.fill = alt_fill

        line_count = max(str(case[i]).count("\n") + 1 for i in range(3, 6))
        sheet.row_dimensions[row_index].height = max(36, min(18 * line_count + 8, 90))

    for col_letter, width in COLUMN_WIDTHS.items():
        sheet.column_dimensions[col_letter].width = width

    status_dv = DataValidation(
        type="list",
        formula1='"Passed,Failed,Blocked,Not Executed"',
        allow_blank=False,
        showDropDown=False,
    )
    status_dv.error = "Chọn Passed, Failed, Blocked hoặc Not Executed"
    status_dv.errorTitle = "Status không hợp lệ"
    status_dv.prompt = "Cập nhật kết quả chạy test"
    status_dv.promptTitle = "Status"
    sheet.add_data_validation(status_dv)
    status_dv.add(f"G2:G{len(TEST_CASES) + 1}")

    workbook.save(output_path)


def main() -> None:
    output_path = Path(__file__).resolve().parent / "test_cases.xlsx"
    build_workbook(output_path)
    print(f"Created {output_path} ({len(TEST_CASES)} test cases)")


if __name__ == "__main__":
    main()
