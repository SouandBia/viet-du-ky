# Cấu hình
| Nhóm | Biến | Ý nghĩa |
|---|---|---|
| API | APP_ENV, CORS_ORIGINS, COOKIE_SECURE | Development/test, origin chính xác, cookie HTTPS khi thích hợp |
| DB | POSTGRES_HOST/PORT/DB/USER/PASSWORD, DATABASE_URL | Kết nối runtime. DATABASE_URL là tùy chọn khi chạy ngoài Compose |
| DDL | POSTGRES_ADMIN_PASSWORD | Chỉ cơ sở dữ liệu và job migration Compose. Tách khỏi runtime |
| Session | JWT_SECRET_KEY, JWT_ACCESS_TOKEN_MINUTES, JWT_REFRESH_TOKEN_DAYS | Khóa tối thiểu 32 ký tự và thời hạn |
| Redis | REDIS_URL, CELERY_BROKER_URL, CELERY_RESULT_BACKEND | Rate limit, broker và kết quả nền |
| NPC | NPC_*_WEIGHT, SIMULATION_SEED, SIMULATION_TICK_SECONDS | Trọng số cộng thành 100, slot có seed ổn định |
| Demo | MARKET_ENABLED, AI_SCENE_ENABLED, COMMUNITY_ENABLED, PAYMENT_ENABLED | Mặc định false, bật riêng từng demo |
| Mock payment | PAYMENT_WEBHOOK_SECRET | Khóa HMAC tối thiểu 32 ký tự nếu bật |
| Rương | TREASURE_CHEST_ENABLED, TREASURE_CHEST_TOTAL_COINS, TREASURE_CHEST_MAX_CLAIMS, TREASURE_CHEST_RESET_HOURS | Bật tính năng và cấu hình ngân sách, lượt mở, giờ tái tạo |
| Giới hạn rương | TREASURE_CHEST_MAX_DAILY_CLAIMS_PER_USER, TREASURE_CHEST_RANDOM_MIN_REWARD, TREASURE_CHEST_RANDOM_MAX_REWARD, TREASURE_CHEST_GLOBAL_DAILY_COINS, TREASURE_CHEST_REQUESTS_PER_MINUTE | Giới hạn lượt và quỹ, cận thưởng, rate limit. Cấu hình lưu bởi admin ưu tiên hơn các mặc định môi trường |
| Cơ sở thật | BRAND_PUBLICATION_ENABLED | Mặc định false. Địa chỉ và tọa độ chỉ hiện sau xác minh và đồng ý công bố |
| GIS | OSM_DATA_MODE | fixture hoặc reviewed cho importer offline |
| Frontend | VITE_API_BASE_URL | Mặc định /api/v1 cùng origin |

Provider mock là giá trị được chấp nhận cho AI, payment, weather và trend. Không bật các cờ live hoặc telemetry. Các trường host/region/model/key của S3, tile, OSM PBF, geocoder, AI, weather/trend, Langfuse, merchant và WS trong template là chỗ dành cho tích hợp tương lai. `APP_TIMEZONE` mặc định hợp đồng Asia/Ho_Chi_Minh, được triển khai cố định cho ngày game. `API_HOST/PORT` tham chiếu khi chạy Uvicorn theo lệnh. Chỉ truyền biến công khai vào Vite.
