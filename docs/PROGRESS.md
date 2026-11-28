# Tiến độ Việt Du Ký

Ngày 27/11/2026. Đã đọc ba tài liệu khởi tạo, 19 skill văn bản và ba reference. Mã nguồn đã được tạo theo các phase bên dưới. Các kết quả local dùng Python 3.10.11, Node 24.15.0, PostgreSQL 16.16/PostGIS 3.7.0 portable, Chrome headless và Redis mô phỏng. Docker Engine và WSL chưa có trên host.

| Phase | Trạng thái | Nội dung và bằng chứng |
|---|---|---|
| P0 | blocked | Tạo instructions từng module, docs, .env, lockfiles, Dockerfiles, Compose và CI. Compose CLI portable 5.6.1 đã qua `config --quiet` cả profile mặc định và test. Chi tiết phần Docker Engine và advisory bên dưới. |
| P1 | verified | PostgreSQL/PostGIS thực. Register, refresh rotation, logout, starter idempotent, lease/renew cạnh tranh, lớp cấm, IDOR, đối soát ví và importer WGS84 qua kiểm thử API. |
| P2 | verified | Chrome đã đi từ bản đồ vào Phaser, di chuyển, va tường, tương tác nghệ nhân, lưu bố cục và tải lại, điều hướng hủy canvas. Backend kiểm tra tọa độ, asset và phiên bản. |
| P3 | verified | Kiểm tra thứ tự bài, hướng dẫn tám bước, công thức, thiếu kho, claim sớm và claim đồng thời. Chrome thu hoạch một mẻ thực tế. |
| P4 | verified | Chrome hoàn thành vòng lặp có NPC mua và cập nhật ví. PostgreSQL kiểm chứng kho/COGS/revenue, nhiều seed, giá cao dẫn đến từ chối, hai session chạy cùng slot và retry cùng task ID qua slot khác. Hai Celery worker độc lập với broker Redis mô phỏng đã nhận cùng task ID và chỉ commit một tick. Redis thật trong Compose còn chờ Engine. |
| P5 | verified | Mode fixture có TTL/fallback, giới hạn giá/cầu, giới hạn marketing và bốn cơ chế. Tích hợp feed ngoài chờ nguồn đã được duyệt. |
| P6 | verified | Mode offline nhận ảnh PNG/JPEG, làm sạch metadata, dựng bố cục có thể sửa, kiểm tra ngữ cảnh, RBAC kiểm duyệt và áp dụng vào đất sở hữu. S3 và provider thật chờ tích hợp. |
| P7 | in_progress | Đã có hồ sơ xác minh demo riêng, duyệt cửa hàng, discovery, lượt người thật, kết bạn, hội chợ tuần và report/takedown. Đã kiểm thử quyền, dữ liệu riêng, lượt ghé và xếp hạng hội chợ. Nhiệm vụ hợp tác và công bố thương hiệu thật còn lại. |
| P8 | blocked | Đã có đơn mock, trạng thái, HMAC, đối soát, RBAC và retry settlement trên PostgreSQL. Thương mại thật chờ quy trình pháp lý, độ tuổi, provider, thẩm định bản đồ và quyền nội dung. |

## Kết quả kiểm thử

- Backend `alembic upgrade head` chạy các migration đến 0011. Seeder có thể chạy lại. `pytest -q` với VDKY_INTEGRATION=1 và Redis mô phỏng **24 passed**.
- Backend Ruff lint/format và mypy qua. `pip check` qua. Kiểm tra nguồn registry, digest và npm lifecycle trong lockfiles qua.
- Frontend ESLint, TypeScript, Vitest/RTL **1 passed** và Vite production build qua. Vite cảnh báo kích thước chunk riêng của MapLibre và Phaser.
- Playwright Chromium với PostGIS thật, tick service và Redis mô phỏng **1 passed**. Phạm vi gồm đăng ký → đất → lưu bố cục → va chạm → học nghề → mẻ → cửa hàng → NPC tạo sale → đối chiếu ví, kho và giá vốn.
- Compose parser chính thức qua. `compose ps` báo thiếu named pipe `docker_engine`. Container images, Nginx runtime và Redis thật còn chờ Docker Engine. CI đã cấu hình, chưa có GitHub run trong workspace.

## Phần còn chặn

- Hạ tầng. `docker compose up --build -d --wait` và `docker compose -p vdky-test run --rm --build tests` cần Docker Engine ở host khác hoặc user cài qua quy trình riêng. Đọc docs/RESUME_CODEX.md.
- Dependency advisory. Auto-review từ chối `npm audit` vì lệnh gửi cây phiên bản dependency ra npm registry. Chỉ kiểm tra cục bộ trong phiên này. Scan advisory có truyền metadata cần quyền riêng.
- Dữ liệu phát hành. Bản đồ hiện dùng fixture không có lớp ranh giới chính thức, quy trình khoai gieo chưa được người làm nghề xác nhận. Các cờ AI/payment/brand thật từ chối bật trong build demo.
- Skills. Đã đối chiếu toàn bộ starter. Không tải hoặc cài skill bên ngoài. Hash và quyết định ở docs/security/SKILL_AUDIT.md.


## 28/11/2026 — Săn rương kho báu

| Hạng mục | Kết quả |
|---|---|
| Schema và bảo toàn dữ liệu | Migration `0012_treasure` chạy trên database test mới và bản test đã có dữ liệu. Số player, bút toán, tổng xu ledger, lượt bán và hồ sơ cũ giữ nguyên sau nâng cấp. |
| API và ví | Pytest **36 passed** hai lần liên tiếp trên PostgreSQL/PostGIS với Redis mô phỏng. Có test tranh lượt cuối, retry cùng key, rollback ví, lượt 0 xu, chuyển chiến lược theo chu kỳ, xác minh trùng, hạn mức cá nhân và trần phát toàn hệ thống. |
| Frontend và hồi quy | Vitest **2 passed**. Playwright Chromium **2 passed**, gồm vòng chơi NPC cũ và màn săn rương đi từ bản đồ, cùng đồ họa ở hai cửa hàng, cộng 50 xu, reload và xem lịch sử. ESLint, TypeScript, Vite build, Ruff, mypy và Compose config qua. |
| Tích hợp và cấu hình | Rương bật mặc định với storefront được duyệt. Công bố địa chỉ thật giữ tắt mặc định, được kiểm tra bằng fixture. Giữ dữ liệu kết nối hiện có trong `.env`. Áp dụng skill nội bộ đã có và bổ sung AGENTS.md cho module rương. |

Hướng dẫn sử dụng và vận hành ở [TREASURE_CHESTS.md](TREASURE_CHESTS.md). Compose được xác nhận cấu hình, còn chạy container phụ thuộc Docker Engine. Trình duyệt dùng PostgreSQL/PostGIS portable với Redis mô phỏng.
