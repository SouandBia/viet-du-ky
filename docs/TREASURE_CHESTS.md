# Săn rương kho báu

## Chơi thử

Tính năng bật mặc định. Bật `COMMUNITY_ENABLED=true` để chủ cửa hàng gửi bản trưng bày từ mục Cộng đồng và quản trị viên duyệt. Cửa hàng đủ điều kiện khi đang mở, còn quyền sử dụng mặt bằng và bản trưng bày đã duyệt khớp lô hiện tại. Các cửa hàng đủ điều kiện xuất hiện theo địa phương trên bản đồ. Người chơi ghé một cửa hàng khác trong game, mở rương miễn phí và xem kết quả hoặc thời điểm tái tạo. Mục Nhân vật lưu cả lượt nhận 0 xu. Có thể tham quan và nhận thưởng bằng tài khoản chưa có cửa hàng. Danh sách tính theo vị trí lô trong game, còn địa chỉ thực tế nằm riêng trong thông tin cơ sở.

```mermaid
sequenceDiagram
  participant P as Người chơi
  participant A as API
  participant D as PostgreSQL
  P->>A: Bản đồ địa phương và ghé cửa hàng
  A->>D: Xác định cửa hàng công khai, chu kỳ và lượt ghé
  P->>A: Mở rương với ID chu kỳ và Idempotency-Key
  A->>D: Khóa tài khoản, khóa rương, kiểm tra lượt và quỹ
  A->>D: Ghi lượt mở, trừ quỹ và cộng ví cùng transaction
  A-->>P: Phần thưởng, lượt còn lại và giờ tái tạo
```

## Phân phối và thời gian

- `RANDOM_DISTRIBUTION` bốc từng giá trị trong khoảng còn khả thi, để các lượt sau vẫn chia hết quỹ và tuân thủ min/max. Backend dùng nguồn ngẫu nhiên hệ thống và xáo thứ tự trước khi lưu. Đây là phân phối ngẫu nhiên có giới hạn, không phải lấy mẫu đều giữa mọi cách chia quỹ.
- `EQUAL_DISTRIBUTION` dùng thương nguyên và chia phần dư thêm 1 xu cho một số lượt, sau đó xáo thứ tự. Ví dụ 103 xu cho 20 lượt cho 17 lượt nhận 5 và 3 lượt nhận 6. Quỹ phải đủ ít nhất 1 xu mỗi lượt.
- Mọi rương có cùng cấu hình quỹ cơ bản. Lịch bắt đầu từ lần truy cập đầu tiên. Khi hết hạn, server tạo chu kỳ hiện tại ở lần truy cập kế tiếp theo mốc hết hạn trước và độ dài chu kỳ mới. Chu kỳ bỏ qua khi không truy cập không tạo xu. Nếu còn xu chưa nhận khi hết hạn, số đó không đi vào lưu thông.
- Trạng thái xác minh, số lượt, ngân sách và thời lượng đóng băng theo chu kỳ. Hạn mức ngày và rate limit áp dụng cho yêu cầu mở mới. API gửi lượt còn lại, kết quả của chính người chơi và mốc UTC. Component rương chỉ dùng dữ liệu chung để dựng hình và hiệu ứng.

## Xác minh cơ sở

Trong Cộng đồng, chủ cửa hàng gửi tên, địa chỉ, tọa độ WGS84 và căn cứ đại diện riêng. Với hồ sơ có tọa độ, quản trị viên xác nhận mã định danh địa điểm từ hồ sơ chính thức. Backend chuẩn hóa và chống trùng mã ở PostgreSQL. Hồ sơ demo trước đây giữ trạng thái cũ. Xác minh thật chỉ có hiệu lực cho cửa hàng và mặt bằng đã duyệt. Thu hồi hoặc chuyển mặt bằng bỏ hiệu lực xác minh cho chu kỳ sau. Quản trị viên có thể thu hồi ở mục Quản trị và chủ hồ sơ có thể rút yêu cầu.

`BRAND_PUBLICATION_ENABLED` mặc định false. Khi bật, tên cơ sở đã xác minh có thể xuất hiện trong thông tin cửa hàng. Địa chỉ và tọa độ cần thêm đồng ý công bố của chủ hồ sơ. Chỉ bật ở môi trường có quyền công bố hoặc fixture kiểm thử. Căn cứ xác minh chỉ hiện trong hàng chờ quản trị, được xóa khi xử lý. Trò chơi dùng lượt ghé ảo, không yêu cầu GPS hay đi đến địa chỉ thật.

## Database và API

Migration `0012_treasure` bổ sung trường xác minh vào `brand_claims`, cùng các bảng `treasure_chests`, `treasure_chest_rewards`, `treasure_visits`, `treasure_chest_claims`, `treasure_daily_mint` và `treasure_policy`. Ràng buộc duy nhất theo (chu kỳ, người chơi) và theo (chu kỳ, vị trí thưởng) bảo vệ chống cấp trùng ở DB. Bút toán dương dùng `ledger.source=treasure_chest`, tham chiếu ID chu kỳ và người nhận. Lượt 0 xu có lịch sử mở.

| API dưới `/api/v1/treasure` | Công dụng |
|---|---|
| GET /shops | Danh sách còn lượt theo người chơi. Lọc `location_id`, dùng `after` theo shop UUID, trang tối đa 50. `available_only=false` hiện cả cửa hàng đã mở/hết lượt |
| GET /shops/{shop_id} | Trạng thái chu kỳ hiện tại, gồm mốc tái tạo |
| POST /shops/{shop_id}/visit | Ghé trong game và lấy scene, trạng thái rương |
| POST /shops/{shop_id}/open | Gửi `{"chest_id":"…"}` và `Idempotency-Key` kiểu UUID. Retry cùng key và nội dung trả kết quả đã commit |
| GET /history | Tối đa 100 lượt mở gần nhất của người dùng |
| GET/PUT /admin/config | Admin đọc hoặc lưu cấu hình chung đã kiểm tra |
| GET /admin/metrics | Admin xem quỹ cấp, xu phát, lượt mở, xu chi và tỷ lệ phát/chi trong ngày |

## Bảo vệ quỹ

Backend xác thực tài khoản và giới hạn yêu cầu mở mỗi phút bằng Redis. Hạn mức ngày theo Asia/Ho_Chi_Minh đếm cả lượt 0 xu. Luồng mở khóa tài khoản, khóa theo cửa hàng, khóa bản ghi quỹ ngày khi ghi xu, rồi ghi ví qua ledger. Retry cùng khóa không tiêu thụ lượt mới. Rollback bao phủ lượt mở, quỹ ngày và ví. Chủ cửa hàng không nhận thưởng từ rương của mình. Lượt ghé chỉ dùng hệ thống thống kê người thật, tách khỏi lượt NPC, đơn hàng và doanh thu.

Cấu hình mặc định ở [.env.example](../.env.example). Trần phát toàn hệ thống mặc định 100.000 xu/ngày. Trang Quản trị → Quản lý rương kho báu hiển thị quỹ đã cấp và xu đã phát, giúp so với xu đã chi trong ledger. Nếu trần ngăn một lượt thưởng dương, lượt đó vẫn còn nguyên để thử sau. Khi thử cân bằng, thay đổi quỹ, số lượt và trần phát cùng nhau, dựa trên số lượng cửa hàng, lượt mở và mức chi thực tế.

## Kiểm thử

Chạy `uv run pytest -q` từ backend. Thêm `VDKY_INTEGRATION=1` với DB PostGIS kiểm thử riêng đã migrate và Redis. Chạy `npm run test`, `npm run build` từ frontend. Để chạy riêng Playwright săn rương, seed world và chạy `python tests/seed_treasure_browser.py` với `APP_ENV=test` trong backend kiểm thử. Chạy ứng dụng với `BRAND_PUBLICATION_ENABLED=true` cho fixture và chạy `npm run test:e2e -- treasure.spec.ts` với `PLAYWRIGHT_TREASURE=1`. Xem [TESTING.md](TESTING.md) cho Redis mô phỏng và Chromium.
