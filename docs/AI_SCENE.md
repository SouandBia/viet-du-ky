# Không gian từ ảnh
Bật `AI_SCENE_ENABLED=true` để mở luồng fixture. Chọn ảnh do mình có quyền ≤ 2 MiB, đồng ý xử lý và gửi PNG/JPEG. Backend bóc EXIF và metadata, chuyển sang RGB PNG rồi lưu riêng trong PostgreSQL. Mỗi tài khoản tối đa năm lượt thành công theo ngày game. Hình được dọn sau 24 giờ bởi worker hoặc xóa ngay khi kiểm duyệt/xóa draft. Giá trị dùng thử bằng ảnh fixture.

Mock chọn bố cục theo kích thước ảnh. Scene schema v1 gồm kích thước, entrance, version và các object có id, asset, x/y, rotation, footprint, collision và interaction. Tọa độ lưới và cấu hình đối tượng được kiểm tra ở backend. Cấm asset ngoài allowlist, đồ chồng nhau, lối vào bị khóa và tương tác không thể đi tới. Bản draft, submitted và moderated được lưu riêng. Lệnh duyệt có version. Bố cục đã duyệt áp dụng cho mặt bằng còn hiệu lực mà người gửi sở hữu. Công bố cửa hàng là luồng kiểm duyệt cộng đồng riêng.

MVP dùng BLOB PostgreSQL có quota để demo local. S3/MinIO và provider vision/generation trả phí là đường mở rộng cần tích hợp và thẩm định trước khi bật. Không gửi ảnh hay prompt ra mạng.
