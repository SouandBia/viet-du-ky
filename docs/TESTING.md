# Kiểm thử

```sh
cd backend
uv run ruff check app tests migrations
uv run ruff format --check app tests migrations
uv run mypy --explicit-package-bases app
uv run pytest -q
```

Unit kiểm tra schema, heat, chi phí, hard gates, Monte Carlo qua nhiều seed, freshness feed, decode ảnh và chữ ký mock. Test tích hợp cần `VDKY_INTEGRATION=1` trên **database kiểm thử riêng đã migrate**, với PostgreSQL/PostGIS thật. Dữ liệu test được lưu trong DB để xác nhận persistence. Với Compose, dùng một project và database test riêng, ví dụ:

```sh
docker compose -p vdky-test run --rm --build tests
```

Nếu chạy local Windows không có Redis, test có thể dùng `VDKY_FAKE_REDIS=1`, `REDIS_URL=redis://127.0.0.1:56379/0` và port trùng `VDKY_FAKE_REDIS_PORT` nếu đổi. File `backend/tests/serve_browser.py` là harness thử Chromium và gọi tick service. Hạ tầng Compose chạy Celery bằng Redis thật. Có thể chạy `python tests/worker_smoke.py` trong backend với APP_ENV=test và database kiểm thử riêng đã migrate/seed để thử gửi cùng task ID cho hai tiến trình Celery. Harness đó mở Redis mô phỏng tại 127.0.0.1:56381 và ghi log trong cache.

```sh
cd frontend
npm ci --ignore-scripts --no-audit
npm run lint
npm run test
npm run build
npx --no-install playwright install chromium
npm run test:e2e
```

Đặt `PLAYWRIGHT_EXPECT_SALE=1` và dùng tick 10 giây cho journey đầy đủ. `PLAYWRIGHT_BASE_URL` mặc định http://localhost:5173. Để kiểm tra săn rương end-to-end, tạo hai cửa hàng fixture bằng `tests/seed_treasure_browser.py` trên DB test và đặt `PLAYWRIGHT_TREASURE=1`. Xem [TREASURE_CHESTS.md](TREASURE_CHESTS.md). Có thể chỉ định Chromium hiện có qua `PLAYWRIGHT_CHROMIUM_EXECUTABLE`. Chạy `python scripts/check_lockfiles.py` với Python 3.11+ hoặc Python venv backend để rà registry, digest và lifecycle cục bộ. Xem kết quả thực tế ở PROGRESS.md.
