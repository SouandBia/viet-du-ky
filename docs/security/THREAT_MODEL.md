# Ranh giới tin cậy
| Ranh giới | Kiểm soát hiện có | Bằng chứng hoặc giới hạn |
|---|---|---|
| Trình duyệt → API | Origin, JWT, Argon2id, cookie HttpOnly, refresh rotation, RBAC, size limit | Test session, thư viện Redis và deny path |
| Player → dữ liệu | Owner scoped query, UUID, idempotency, optimistic scene version | API và PostgreSQL concurrency |
| Nghiệp vụ → DB | Bind params, khóa row và advisory, append-only ledger, FK và CHECK | Migration, lease, claim và sale concurrency |
| Worker → DB | Seed/version, one slot, late ack, session riêng, latest slot only | Test dịch vụ với hai session, Compose Redis đã khai báo |
| Ảnh và proof | Consent, quota, decode an toàn, metadata removal, kiểm duyệt có role, TTL | Test mock, không gửi qua provider |
| Payment mock | HMAC, timestamp, SKU server, idempotency theo order/event | Test signature và settle hai request |
| Supply chain | Locks, digest, registry allowlist, wheel-only và npm ignore-scripts | Kiểm tra cục bộ; xem SKILL_AUDIT.md |

Rương dùng giới hạn Redis theo tài khoản, giới hạn ngày, trần phát xu toàn hệ thống và khóa DB để tránh đua lượt cuối. Mỗi phần thưởng được ràng buộc với lượt ghé đúng chu kỳ/mặt bằng và một bút toán nếu dương. Mã xác minh trùng bị chặn trước khi một cơ sở thứ hai có thể dùng chiến lược chia đều.

Các rủi ro cần xử lý trước public gồm chống bot và abuse trên quy mô lớn, vòng đời riêng tư/tuổi và lưu proof, quan sát cảnh báo, SBOM/advisory được cho phép, kiểm định GIS và provider. Quy tắc về tài sản và dữ liệu thực tế do PROJECT_SPEC.md và các quyết định phát hành chi phối.
