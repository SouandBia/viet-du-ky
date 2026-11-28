# Vận hành
Compose dùng mạng riêng cho DB, Redis và API. Nginx publish loopback 5173. Job migration cấp quyền SQL riêng cho runtime. Các container backend và frontend chạy non-root. Chi tiết cấu hình xem compose.yaml.

Sao lưu database local đang chạy bằng `docker compose exec postgres pg_dump -U postgres -Fc -f /tmp/vietduky.dump vietduky`, sau đó `docker compose cp postgres:/tmp/vietduky.dump ./vietduky.dump`. Giữ dump trong vùng riêng, vì có thể chứa dữ liệu tài khoản. Để diễn tập phục hồi, tạo database test trống, copy dump vào container và chạy `pg_restore --exit-on-error -U postgres -d vietduky_restore /tmp/vietduky.dump`. So sánh row counts, migration head và đối soát ledger trước khi thay database nào.

Phát hành thương mại cần TLS, secrets manager, backup/restore định kỳ, log redaction, advisory scan, DB role, quota, kiểm định maps/asset và review pháp lý. Các cổng khác gồm phát hành game, độ tuổi và quyền riêng tư, thanh toán, hoàn tiền, thuế, quyền sử dụng địa chỉ/ảnh/thương hiệu. Đóng các cờ tích hợp thật cho đến khi có phê duyệt. Định hướng pháp lý gốc ở phần XIV của PROJECT_SPEC.md.
