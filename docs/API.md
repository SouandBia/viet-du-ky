# API
REST dùng tiền tố `/api/v1`. OpenAPI là nguồn schema. Gọi với `Authorization: Bearer <access>` sau xác thực. Với register/login/refresh/logout, gửi Origin trong allowlist. Refresh lấy cookie HttpOnly. Với thao tác kinh tế và tiến độ, gửi UUID trong `Idempotency-Key`. Retry cùng key và body trả kết quả giao dịch trước. Đổi body với cùng key trả 409.

| Nhóm | Tuyến chính |
|---|---|
| Tài khoản | POST /auth/register, /auth/login, /auth/refresh, /auth/logout |
| Người chơi | GET/PUT /me, GET /wallet |
| GIS | GET /world, POST /land/lease, POST /land/renew |
| Không gian | GET/PUT /scenes/{scene_id} |
| Học nghề | GET /career, POST /career/lesson |
| Rương | GET /treasure/shops, GET /treasure/shops/{id}, POST /treasure/shops/{id}/visit và /open, GET /treasure/history, quản lý tại /treasure/admin |
| Kho | GET /inventory, POST /inventory/materials, POST /inventory/recover |
| Xưởng | POST /production, POST /production/{id}/finish |
| Cửa hàng | GET/PUT /business, POST /business/hire |
| Mô phỏng | GET /economy/status, POST /economy/tick (admin) |
| Market demo | GET /market, POST /market/campaigns |
| Bố cục từ ảnh | /ai-scenes, /ai-scenes/{id}/submit, /ai-scenes/{id}/apply |
| Cộng đồng và thương hiệu | /community, /community/fair, /brands, hàng chờ moderation dành cho admin |
| Thanh toán demo | /payments/orders, /payments/mock-webhook, /payments/reconciliation |
| Trạng thái | /health, /ready, GET /features |

Ví dụ gửi ý định thuê với JSON `{"property_id":"shops-east"}`. Server tính phí, kiểm tra lớp bảo vệ, xác thực người dùng và khóa lô trong cùng transaction. Lệnh finish chỉ nhận nhiệt và thời gian mà người chơi đã chọn, chất lượng do server tính.

Lỗi chuẩn `{"detail":"land_forbidden"}`. 401 yêu cầu session, 403 sai Origin hoặc không đủ quyền, 404 tài nguyên ngoài phạm vi hoặc tính năng tắt, 409 xung đột, 422 dữ liệu không hợp lệ và 429 giới hạn tần suất. Lỗi schema cho biết trường và loại lỗi, không trả lại giá trị nhập. Lấy `X-Request-ID` để đối chiếu log.
