# Việt Du Ký

Game mô phỏng khởi nghiệp tại làng nghề Hải Ninh. Người chơi nhận đất và ví xu, điều khiển nhân vật trong xưởng, học tám bước làm khoai gieo, sản xuất rồi kinh doanh với khách NPC. Bản đồ và nội dung nghề đang dùng dữ liệu thử nghiệm.

## Khởi động bằng Docker Compose

Cần Docker Engine + Docker Compose v2 hoặc Docker Desktop ở chế độ Linux containers, và Python 3.10 trở lên để tạo cấu hình. Trên Windows dùng PowerShell tại thư mục dự án.

```sh
python scripts/init_env.py
docker compose config --quiet
docker compose up --build -d --wait
```

Mở **http://localhost:5173**. Compose tự chờ PostgreSQL/Redis, chạy migration và seed, sau đó khởi động API, UI, Celery worker và scheduler. Kiểm tra **http://localhost:5173/ready** và tài liệu API trong [docs/API.md](docs/API.md). OpenAPI ở **http://localhost:5173/openapi.json**. FastAPI dev phục vụ Swagger ở **http://localhost:8000/docs** khi backend chạy trực tiếp. Swagger mặc định dùng asset CDN. Game không cần API key hay tile bên ngoài.

Script tạo secret local trong `.env` và giữ các giá trị người dùng đã nhập. Nếu đã tự copy `.env.example` và để trống, điền `POSTGRES_PASSWORD`, `POSTGRES_ADMIN_PASSWORD` và `JWT_SECRET_KEY` bằng giá trị ngẫu nhiên. Khóa JWT cần ít nhất 32 ký tự. Cấu hình mặc định không publish DB hoặc Redis. Nếu thay đổi origin UI, cập nhật `CORS_ORIGINS` chính xác. Đừng đưa `.env` vào Git hoặc chia sẻ đầu ra `docker compose config` có chứa secret.

## Vòng chơi thử

1. Đăng ký một tài khoản và nhận đất khởi nghiệp cùng 100 xu.
2. Từ bản đồ chọn **Hải Ninh**, rồi **Vào xưởng Hải Ninh**. Dùng WASD hoặc mũi tên tới gần nghệ nhân và nhấn E.
3. Chọn câu trả lời theo hướng dẫn. Hoàn thành tám bài để nhận công thức và 20 xu.
4. Mở **Kho và nghề**, mua hai củ khoai, bắt đầu mẻ. Điều chỉnh nhiệt độ và thời gian trên hai thanh trượt. Thu hoạch sau thời gian xử lý.
5. Mở **Cửa hàng**, đăng ký cơ sở mô phỏng trên đất đang dùng và đặt giá. Thử 6–12 xu. Worker xử lý lượt khách theo chu kỳ, mỗi lượt ghé có thể mua hoặc rời đi.
6. Xem ví, kho, doanh thu, giá vốn và lý do từ chối. Bạn có thể chỉnh bố cục mặt bằng từ bản đồ hoặc thuê thêm lô đủ điều kiện.

## Săn rương kho báu

Từ bản đồ Hải Ninh, chọn cửa hàng ở mục **Săn rương kho báu**, vào tham quan và mở rương miễn phí. Lịch sử và số xu nhận được nằm trong mục Nhân vật. Cửa hàng cần đang mở, có mặt bằng hợp lệ và bản trưng bày được quản trị viên duyệt. Bật `COMMUNITY_ENABLED=true` nếu cần gửi và duyệt bản trưng bày. Với cơ sở thực tế, chủ cửa hàng gửi hồ sơ riêng qua mục Cộng đồng. Quản trị viên duyệt mã địa điểm và quản lý quỹ trong mục Quản trị. Xem [hướng dẫn săn rương](docs/TREASURE_CHESTS.md).

## Phát triển ngoài Compose

Cần Python 3.10+, `uv`, Node.js 24, PostgreSQL 16 với PostGIS và Redis. Tạo database riêng. Đặt `POSTGRES_HOST=127.0.0.1`, `REDIS_URL=redis://127.0.0.1:6379/0`, broker dùng Redis DB 1, result backend DB 2. Dùng tài khoản có quyền DDL cho migration, và tài khoản hạn chế cho tiến trình ứng dụng. Xem [môi trường](docs/ENVIRONMENT.md).

```sh
cd backend
uv sync --locked --no-build
uv run alembic upgrade head
uv run python -m app.modules.world.seed
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Trong hai terminal backend khác, chạy worker và scheduler. Dùng tùy chọn `--pool=solo` khi chạy worker thử trên Windows.

```sh
uv run celery -A app.workers.celery_app:celery worker --loglevel=WARNING
uv run celery -A app.workers.celery_app:celery beat --loglevel=WARNING
```

```sh
cd frontend
npm ci --ignore-scripts --no-audit
npm run dev
```

Trên Windows có thể dùng `npm.cmd`. Truy cập qua `http://localhost:5173` để dùng origin mặc định. Dùng cổng 8000 cho Vite proxy. Chi tiết chạy unit, integration và Playwright ở [docs/TESTING.md](docs/TESTING.md).

## Vận hành môi trường local

- Chạy lại migration và seed bằng `docker compose run --rm migrate`.
- Tạo quyền admin cho tài khoản thử đã đăng ký bằng `docker compose exec backend python -m app.modules.admin.grant_role TEN_DANG_NHAP`.
- Dùng `docker compose ps` và `docker compose logs migrate backend worker scheduler` khi readiness lỗi. Kiểm tra cổng 5173, PostGIS extension, secret DB và Redis, sau đó xem [hướng dẫn vận hành](docs/DEPLOYMENT.md).
- `docker compose down` giữ dữ liệu. `docker compose down -v` xóa database local. Chỉ dùng khi đã sao lưu và thật sự muốn reset.
- Market mở rộng, không gian từ ảnh, cộng đồng và gói xu demo có feature flag. Mặc định tắt. Bật từng flag trong [.env.example](.env.example) rồi khởi tạo lại container liên quan. Phát hành công khai và thanh toán thật vẫn cần thẩm định riêng.

Xem [tiến độ](docs/PROGRESS.md), [kiến trúc](docs/ARCHITECTURE.md) và [ma trận yêu cầu](docs/REQUIREMENTS.md).
