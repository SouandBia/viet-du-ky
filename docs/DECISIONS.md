# Quyết định
- Chọn Python từ 3.10 để tương thích host, Python 3.12 trong image, Node.js 24. Giữ nguyên tài liệu gốc và cấu hình máy. Workspace đầu vào chưa có Git repository.
- Dùng một vùng demo Hải Ninh với geometry tổng hợp và nội dung nghề thử nghiệm. Import GeoJSON diện hẹp cần phê duyệt nguồn và giấy phép. Dữ liệu bản đồ phát hành phải kiểm định riêng.
- Quy trình mặc định offline, không dùng tile, AI hay thanh toán thật. Bản ảnh mock lưu BLOB riêng có quota và TTL trong PostgreSQL. S3/MinIO dành cho tích hợp khi làm thật.
- Một cửa hàng mỗi người trong MVP, một đơn vị thành phẩm cho mỗi hai củ khoai nguyên liệu. Phí nhân viên thử nghiệm 20 xu một lần cho mở rộng capacity. Tất cả số liệu thử cân bằng.
- Tiền là xu nguyên. Giá vốn FIFO, ledger append-only. MVP dùng uniform/performance 40:30, chế độ mở rộng dùng 40/30/20/10. Render gameplay không cấp quyền ghi kinh tế.
- Do Windows chưa có Docker Engine/WSL, dùng PostgreSQL 16.16/PostGIS 3.7.0 portable ở loopback và Redis mô phỏng cho kiểm thử local. Compose chạy Redis thật khi có Docker. Binary kiểm thử portable được giữ trong cache bỏ qua Git.
- Chỉ dùng skill văn bản cục bộ. 19 skill starter đã bao phủ các workflow hiện có, nên không bổ sung skill trùng."

