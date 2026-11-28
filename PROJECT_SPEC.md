# TỔNG HỢP Ý TƯỞNG VÀ ĐỊNH HƯỚNG PHÁT TRIỂN DỰ ÁN GAME MÔ PHỎNG KINH DOANH VIỆT NAM

## I. TỔNG QUAN DỰ ÁN

**Tên dự án tạm thời:** Việt Du Ký.

**Thể loại:** Business Simulation RPG, Open World, Economic Simulation.

**Nền tảng:** Web Game.

**Đồ họa định hướng:** 2D Pixel Art hoặc Isometric 2D.

### 1. Ý tưởng chính

Xây dựng một game mô phỏng hoạt động khởi nghiệp, sản xuất, kinh doanh và khám phá trên bản đồ địa lý Việt Nam thực tế.

Người chơi có thể đến các vùng đất đặc trưng của Việt Nam để tìm hiểu đặc sản, nghề truyền thống, hiện tượng tự nhiên và trải nghiệm quá trình sản xuất thông qua các nhiệm vụ trong game.

Sau khi học nghề, người chơi có thể xây dựng cơ sở sản xuất, thuê mặt bằng, mở cửa hàng, kinh doanh và phát triển thương hiệu của riêng mình.

Game mô phỏng một phần hoạt động kinh doanh ngoài đời thực, từ việc tìm kiếm mặt bằng, đăng ký hộ kinh doanh, học nghề, đầu tư thiết bị đến sản xuất, định giá và quản lý doanh thu.

Đặc biệt, các hộ kinh doanh ngoài đời có thể tìm đến đúng vị trí cơ sở kinh doanh của mình trên bản đồ game, thuê mặt bằng, xây dựng cửa hàng tương ứng và xác minh rằng cơ sở đó có tồn tại ngoài đời.

Người chơi khác thông qua quá trình khám phá game có thể biết đến địa chỉ và thương hiệu thực tế của cơ sở này.

### 2. Mục tiêu dự án

- Xây dựng một game giải trí có khả năng giữ chân người chơi lâu dài.
- Quảng bá đặc sản, làng nghề, văn hóa và thiên nhiên Việt Nam.
- Giúp người chơi trải nghiệm và rèn luyện tư duy kinh doanh.
- Tạo cơ hội để các hộ kinh doanh nhỏ được nhiều người biết đến.
- Xây dựng nền kinh tế ảo có khả năng phản ánh một phần thị trường thực tế.
- Tạo doanh thu thông qua hoạt động nạp tiền và các dịch vụ trong game.

### 3. Nguyên tắc phát triển

Game phải ưu tiên tính giải trí. Việc học hỏi kiến thức, trải nghiệm nghề nghiệp và nhận diện thương hiệu thực tế là những giá trị phát sinh trong quá trình chơi.

Không xây dựng một website quảng cáo được khoác lên hình thức game.

---

# II. CÁC CHỨC NĂNG CHÍNH

## 1. Quản lý tài khoản và nhân vật

- Đăng ký, đăng nhập, đăng xuất.
- Tạo và tùy chỉnh nhân vật.
- Quản lý ví tiền game.
- Quản lý tài sản, nguyên liệu và vật phẩm.
- Quản lý kỹ năng nghề nghiệp.
- Quản lý thành tích và danh hiệu.
- Quản lý lịch sử kinh doanh.
- Quản lý các mặt bằng đang sử dụng.
- Quản lý những cửa hàng thuộc sở hữu của người chơi trong game.
- Lưu lại toàn bộ tiến trình phát triển.

## 2. Xây dựng bản đồ Việt Nam thực tế

Sử dụng dữ liệu bản đồ địa lý thực tế của Việt Nam thay vì tạo ra một thế giới hoàn toàn giả tưởng.

Bản đồ được chia thành ba cấp độ:

### Cấp độ 1: Bản đồ quốc gia

- Hiển thị các vùng miền và địa phương.
- Hiển thị đặc sản và làng nghề.
- Hiển thị địa danh và khu vực tự nhiên.
- Di chuyển giữa các địa phương.
- Tìm kiếm vùng đất để học nghề.
- Khám phá thị trường kinh doanh.

### Cấp độ 2: Bản đồ địa phương

- Hiển thị đường giao thông.
- Hiển thị các công trình công cộng.
- Hiển thị các khu dân cư.
- Hiển thị các mặt bằng kinh doanh.
- Tìm kiếm địa chỉ thực tế.
- Xem thông tin khu vực.
- Lựa chọn và thuê mặt bằng.

### Cấp độ 3: Không gian game tương tác

- Điều khiển nhân vật.
- Tham quan cửa hàng.
- Khám phá cơ sở sản xuất.
- Tương tác với NPC.
- Thực hiện các nhiệm vụ học nghề.
- Sản xuất và kinh doanh.
- Xây dựng và trang trí cửa hàng.

Bản đồ địa lý được hiển thị bằng công nghệ GIS, còn không gian tương tác được xây dựng bằng Game Engine 2D.

## 3. Khởi tạo và phân loại đất đai

Trước khi cho người chơi thuê đất, hệ thống cần phân loại bản đồ và mô phỏng sẵn những công trình đã tồn tại ngoài đời.

| Loại đất hoặc công trình | Quyền thuê trong game |
|---|---|
| Đất khởi nghiệp | Cấp miễn phí |
| Đất thương mại | Có thể thuê |
| Đất sản xuất | Có thể thuê |
| Đất nông nghiệp | Có thể thuê theo chức năng |
| Đất dân cư | Có điều kiện |
| Trụ sở công an | Không cho thuê |
| Trụ sở UBND | Không cho thuê |
| Cơ quan nhà nước | Không cho thuê |
| Trường học | Không cho thuê |
| Bệnh viện | Không cho thuê |
| Công viên công cộng | Không cho thuê |
| Đường giao thông | Không cho thuê |
| Khu vực quốc phòng, an ninh | Không cho thuê |
| Di tích lịch sử | Không cho thuê |
| Sông, hồ, biển | Không cho thuê |
| Khu vực bảo tồn | Không cho thuê |
| Khu vực chưa xác định | Chờ kiểm duyệt |

Các công trình công cộng được khởi tạo trước và không cho phép người chơi phá bỏ hoặc xây dựng đè lên.

Có thể sử dụng những công trình công cộng làm địa điểm thực hiện nhiệm vụ trong game.

Ví dụ:

- Đến cơ quan hành chính mô phỏng để đăng ký hộ kinh doanh.
- Đến chợ để mua nguyên liệu từ hệ thống.
- Đến bưu điện để sử dụng dịch vụ vận chuyển.
- Đến làng nghề để học kỹ năng sản xuất.

Lưu ý: Đây là hệ thống phân loại đất phục vụ gameplay, không phải bản đồ địa chính hoặc thông tin xác nhận quyền sử dụng đất ngoài đời.

## 4. Cấp đất khởi nghiệp và thuê mặt bằng

Khi tạo tài khoản, mỗi người chơi được cấp một mảnh đất miễn phí.

Mảnh đất này là tài sản khởi nghiệp để người chơi có thể bắt đầu sản xuất, kinh doanh và kiếm tiền.

Các quy tắc đã thống nhất:

- Mỗi người chơi có một mảnh đất khởi nghiệp miễn phí.
- Tất cả mặt bằng bổ sung đều phải thuê bằng xu.
- Không bán đất vĩnh viễn.
- Thuê đất theo chu kỳ.
- Muốn tiếp tục sử dụng mặt bằng phải gia hạn.
- Người chơi có thể kiếm xu hoặc nạp tiền để thanh toán tiền thuê.
- Không cho phép bán lại quyền thuê đất giữa người chơi.
- Giá thuê phụ thuộc vào vị trí và tiềm năng kinh doanh mô phỏng.
- Có cơ chế giới hạn số lượng mặt bằng nhằm tránh đầu cơ.
- Khi hết hạn thuê, có thể thu hồi quyền sử dụng mặt bằng nhưng bảo lưu thiết bị và tài sản của người chơi.

Người chơi có thể tìm đến vị trí quê hương, nơi đang sinh sống hoặc địa chỉ cơ sở kinh doanh ngoài đời để thuê mặt bằng tương ứng.

Quyền thuê mặt bằng chỉ tồn tại trong game, không liên quan đến quyền sở hữu đất thực tế.

## 5. Khám phá địa phương và học nghề

Người chơi không thể tự động sản xuất mọi loại đặc sản ngay khi bắt đầu game.

Muốn học một nghề, người chơi phải đến vùng đất đặc trưng của nghề đó và hoàn thành các nhiệm vụ.

Ví dụ:

| Địa phương hoặc vùng văn hóa | Nghề và nội dung trải nghiệm |
|---|---|
| Hải Ninh, Quảng Bình | Làm khoai gieo |
| Đắk Lắk | Trồng và chế biến cà phê |
| Hội An | Làm đèn lồng |
| Huế | Làm nón bài thơ |
| Bến Tre | Làm kẹo dừa |
| Ninh Thuận | Làm muối |
| Phú Quốc | Sản xuất nước mắm |
| Phong Nha | Khám phá hang động |
| Hà Giang | Khám phá mùa hoa và thiên nhiên |

Tên vùng văn hóa có thể được giữ lại để thể hiện bản sắc địa phương, đồng thời dữ liệu hành chính trên bản đồ cần cập nhật theo thực tế.

### Ví dụ: Học nghề làm khoai gieo Hải Ninh

Người chơi đến Hải Ninh và tham gia các nhiệm vụ:

1. Tìm hiểu nguyên liệu.
2. Thu hoạch khoai.
3. Chuẩn bị khoai.
4. Luộc khoai.
5. Thái khoai.
6. Phơi khoai.
7. Kiểm tra chất lượng.
8. Đóng gói thành phẩm.

Sau khi hoàn thành nhiệm vụ, người chơi mở khóa công thức và kỹ năng sản xuất tương ứng.

Quy trình nghề nghiệp cần được xác minh với người làm nghề thực tế trước khi xây dựng nội dung chính thức.

Hệ thống nghề nghiệp bao gồm:

- Cấp độ nghề.
- Điểm kinh nghiệm.
- Công thức sản xuất.
- Kỹ năng chuyên môn.
- Nhiệm vụ nâng cao.
- Danh hiệu nghệ nhân.
- Nâng cấp công cụ sản xuất.

Việc nạp tiền không tự động thay thế yêu cầu hoàn thành nhiệm vụ học nghề.

## 6. Mô phỏng đăng ký hộ kinh doanh

Game mô phỏng quá trình khởi nghiệp tại Việt Nam.

Người chơi thực hiện các hoạt động như:

- Lựa chọn ngành nghề kinh doanh.
- Học kỹ năng cần thiết.
- Tìm kiếm mặt bằng.
- Thuê mặt bằng.
- Đặt tên hộ kinh doanh.
- Đăng ký kinh doanh mô phỏng.
- Nhận giấy chứng nhận trong game.
- Đầu tư thiết bị.
- Mua nguyên liệu.
- Xây dựng cửa hàng.
- Bắt đầu kinh doanh.
- Quản lý chi phí và thuế mô phỏng.
- Thay đổi hoặc mở rộng ngành nghề.

Các thủ tục được đơn giản hóa để tạo trải nghiệm giải trí, nhưng vẫn lấy cảm hứng từ hoạt động kinh doanh thực tế tại Việt Nam.

## 7. Sản xuất và chế biến sản phẩm

Người chơi tham gia trực tiếp vào quá trình sản xuất.

Các chức năng:

- Mua nguyên liệu từ hệ thống.
- Trồng trọt và thu hoạch.
- Sử dụng công cụ và máy móc.
- Thực hiện mini-game sản xuất.
- Điều chỉnh nhiệt độ, thời gian và các thông số chế biến.
- Kiểm tra chất lượng sản phẩm.
- Đóng gói sản phẩm.
- Thiết kế bao bì.
- Quản lý kho.
- Nâng cấp dây chuyền sản xuất.
- Nghiên cứu công thức mới.
- Tự động hóa một phần quá trình sản xuất.

Chất lượng sản phẩm phụ thuộc vào:

- Chất lượng nguyên liệu.
- Kỹ năng người chơi.
- Công thức sản xuất.
- Thiết bị.
- Điều kiện môi trường.
- Mức độ chính xác khi thực hiện nhiệm vụ.

## 8. Xây dựng và quản lý cửa hàng

Người chơi có thể:

- Xây dựng cửa hàng.
- Thiết kế mặt tiền.
- Trang trí nội thất.
- Thiết kế biển hiệu.
- Bố trí thiết bị và máy móc.
- Sắp xếp khu vực sản xuất.
- Thuê nhân viên NPC.
- Quản lý kho hàng.
- Quản lý năng lực phục vụ.
- Định giá sản phẩm.
- Quản lý doanh thu.
- Quản lý chi phí và lợi nhuận.
- Nâng cấp cửa hàng.
- Mở rộng chi nhánh.

Mỗi cửa hàng có các chỉ số như:

- Chất lượng sản phẩm.
- Giá bán.
- Uy tín.
- Độ nổi tiếng.
- Chất lượng phục vụ.
- Năng lực sản xuất.
- Năng lực phục vụ khách hàng.
- Lượng khách ghé thăm.
- Tỷ lệ khách mua hàng.
- Tỷ lệ khách quay lại.
- Doanh thu và lợi nhuận.

---

# III. HỆ THỐNG TIỀN TỆ VÀ KINH TẾ

## 1. Hệ thống tiền tệ

Đã thống nhất chỉ sử dụng một loại tiền trong game, tạm gọi là xu.

Người chơi có hai cách để nhận xu:

- Chơi game, làm nhiệm vụ và kinh doanh để kiếm xu.
- Nạp tiền thật để chuyển đổi thành xu.

Xu kiếm được và xu từ việc nạp tiền được hiển thị chung trong ví người chơi.

Backend vẫn cần lưu nguồn gốc giao dịch để quản lý, thống kê và kiểm tra gian lận.

Xu được sử dụng để:

- Thuê mặt bằng.
- Gia hạn mặt bằng.
- Mua nguyên liệu.
- Mua máy móc.
- Mua thiết bị.
- Xây dựng cửa hàng.
- Trang trí cửa hàng.
- Thuê nhân viên NPC.
- Vận chuyển hàng hóa.
- Nâng cấp cơ sở sản xuất.
- Thu hút khách hàng NPC.
- Sử dụng dịch vụ AI phục vụ gameplay.

### Các nguyên tắc giới hạn

- Không cho phép đổi xu ngược thành tiền thật.
- Không chuyển xu trực tiếp giữa người chơi.
- Không dùng xu mua sản phẩm thật.
- Không cho phép mua bán mặt bằng ảo trực tiếp giữa người chơi.
- Không triển khai mua bán vật phẩm trực tiếp giữa người chơi khi chưa có căn cứ pháp lý phù hợp.

Nền kinh tế hiện tại được định hướng vận hành chủ yếu giữa người chơi và hệ thống NPC.

## 2. Nguồn tạo ra tiền game – Money Source

- Hoàn thành nhiệm vụ.
- Bán sản phẩm cho NPC.
- Cung cấp dịch vụ cho NPC.
- Phần thưởng thành tích trong game.
- Phần thưởng sự kiện trong game.
- Nạp tiền thật.

## 3. Nguồn tiêu hao tiền game – Money Sink

- Thuê mặt bằng.
- Mua nguyên liệu từ hệ thống.
- Mua thiết bị.
- Chi phí vận chuyển.
- Chi phí nhân viên.
- Bảo trì máy móc.
- Thuế mô phỏng.
- Marketing trong game.
- Trang trí và nâng cấp cửa hàng.

Cần cân bằng giữa lượng tiền được tạo ra và lượng tiền bị tiêu hao để hạn chế lạm phát.

## 4. Mô phỏng thị trường

Thị trường trong game có sự biến động theo:

- Cung và cầu.
- Số lượng cửa hàng.
- Mùa vụ.
- Thời tiết.
- Xu hướng thực tế.
- Nhu cầu của khách hàng NPC.
- Giá nguyên liệu.
- Chi phí vận chuyển.
- Lễ hội và sự kiện.
- Kết quả kinh doanh của người chơi.

Người chơi phải tính toán và thay đổi chiến lược thay vì chỉ đăng nhập nhận một lượng tiền cố định mỗi ngày.

---

# IV. HỆ THỐNG KHÁCH HÀNG NPC

## 1. Khái niệm

NPC là nhân vật do hệ thống điều khiển, không phải người chơi thật.

Khách hàng NPC sẽ tìm kiếm cửa hàng, ghé thăm, đánh giá sản phẩm và quyết định có mua hàng hay không.

NPC là nguồn khách hàng chính giúp nền kinh tế game hoạt động ngay cả khi số lượng người chơi thực tế còn thấp.

## 2. Đặc điểm của NPC

Mỗi NPC có thể có những đặc điểm khác nhau:

- Nghề nghiệp.
- Thu nhập.
- Ngân sách mua hàng.
- Nhu cầu hiện tại.
- Sở thích.
- Mức độ nhạy cảm với giá.
- Mức độ quan tâm đến chất lượng.
- Mức độ kiên nhẫn.
- Vị trí hiện tại.
- Mức độ trung thành với cửa hàng.
- Thói quen mua sắm.
- Khả năng quay lại.

Ví dụ:

Một NPC sinh viên có ngân sách thấp sẽ ưu tiên cửa hàng có giá hợp lý.

Một NPC khách du lịch có thể chấp nhận giá cao hơn nếu sản phẩm đặc sắc và chất lượng tốt.

## 3. Các cơ chế phân phối khách hàng

Đã thống nhất bốn cơ chế chính.

### A. Random đồng đều

Một phần khách hàng được phân phối ngẫu nhiên với xác suất như nhau giữa các cửa hàng đủ điều kiện phục vụ trong cùng nhóm nhu cầu hoặc khu vực.

Không phụ thuộc vào:

- Số tiền người chơi đã nạp.
- Doanh thu trước đó.
- Mức độ nổi tiếng.
- Thời gian tham gia game.

Mục đích:

- Tạo cơ hội cho tất cả người chơi.
- Giúp cửa hàng mới có cơ hội đông khách.
- Tạo sự bất ngờ giữa các ngày.
- Hạn chế việc cửa hàng lớn thống trị thị trường.
- Giúp người chơi miễn phí vẫn có khả năng phát triển.

Số khách thực tế của mỗi cửa hàng vẫn có thể khác nhau giữa các ngày mặc dù xác suất lựa chọn ban đầu là đồng đều.

### B. Phân phối theo hiệu quả kinh doanh

Một phần NPC được điều hướng dựa trên kết quả kinh doanh trước đó của cửa hàng.

Các yếu tố xem xét:

- Doanh thu.
- Tốc độ tăng trưởng doanh thu.
- Doanh thu trung bình trong những ngày gần nhất.
- Tỷ lệ khách mua hàng.
- Mức độ hài lòng.
- Tỷ lệ khách quay lại.
- Chất lượng phục vụ.
- Uy tín cửa hàng.

Nếu cửa hàng tận dụng tốt cơ hội khách hàng ngẫu nhiên, họ có thể tạo ra doanh thu cao và tăng khả năng nhận thêm khách trong tương lai.

Không nên chỉ dựa vào tổng doanh thu vì có thể khiến cửa hàng lớn ngày càng chiếm ưu thế.

Cần sử dụng giới hạn trọng số và dữ liệu theo thời gian để tạo cơ hội cạnh tranh.

### C. Phân phối theo xu hướng ngoài đời thực

Sử dụng dữ liệu đời sống thực tế để thay đổi nhu cầu của NPC.

Ví dụ:

- Trà sữa đang thịnh hành: tăng nhu cầu trà sữa.
- Thời tiết lạnh: tăng nhu cầu đồ ăn nóng.
- Mùa hè: tăng nhu cầu đồ uống giải khát.
- Tết Nguyên đán: tăng nhu cầu đặc sản và quà biếu.
- Mùa du lịch: tăng lượng khách ở khu vực du lịch.
- Mùa thu hoạch cà phê: thay đổi nguồn cung và giá nguyên liệu.
- Một địa phương tổ chức lễ hội: tăng lượng khách NPC tại địa phương đó.

Module xử lý xu hướng được gọi là Real-world Trend Engine.

### D. Phân phối theo marketing bằng xu

Người chơi có thể bỏ xu để tăng khả năng khách hàng NPC biết đến và ghé thăm cửa hàng.

Xu sử dụng có thể đến từ:

- Tiền kiếm được trong game.
- Tiền thật nạp vào game.

Marketing chỉ tạo thêm cơ hội tiếp cận khách hàng, không đảm bảo doanh thu hoặc lợi nhuận.

Cần có giới hạn tác động marketing và hiệu quả giảm dần khi tăng ngân sách để tránh Pay-to-win.

## 4. Tỷ lệ phân phối NPC đề xuất

| Cơ chế | Tỷ lệ thử nghiệm |
|---|---:|
| Random đồng đều | 40% |
| Hiệu quả kinh doanh | 30% |
| Xu hướng thực tế | 20% |
| Marketing bằng xu | 10% |

Các tỷ lệ này chỉ là thông số khởi tạo để thử nghiệm, chưa phải tỷ lệ chính thức.

Nếu không có cửa hàng đủ điều kiện nhận khách từ một nhóm, hệ thống có thể phân bổ lại lượng khách chưa sử dụng.

---

# V. THUẬT TOÁN RA QUYẾT ĐỊNH MUA HÀNG CỦA NPC

Đây là chức năng quan trọng vừa được bổ sung.

## 1. Nguyên tắc cốt lõi

THU HÚT ĐƯỢC KHÁCH HÀNG KHÔNG ĐỒNG NGHĨA VỚI BÁN ĐƯỢC HÀNG.

Cho dù NPC được điều hướng đến cửa hàng bằng cơ chế random, doanh thu, xu hướng hay marketing thì tất cả NPC đều phải trải qua quá trình đánh giá trước khi quyết định mua hàng.

Không được mặc định rằng tất cả khách hàng ghé thăm đều tạo ra doanh thu.

## 2. Luồng hành vi khách hàng

NPC phát sinh nhu cầu

→ Hệ thống lựa chọn cửa hàng tiềm năng

→ NPC biết đến hoặc ghé thăm cửa hàng

→ Kiểm tra sản phẩm có phù hợp nhu cầu không

→ Kiểm tra giá bán

→ Kiểm tra ngân sách

→ Đánh giá chất lượng

→ Đánh giá thời gian chờ và dịch vụ

→ Quyết định mua hoặc rời đi

→ Nếu mua: tạo doanh thu cho cửa hàng

→ Đánh giá trải nghiệm

→ Cập nhật khả năng quay lại trong tương lai.

## 3. Các yếu tố quyết định mua hàng

### Giá bán

NPC so sánh giá bán với:

- Ngân sách cá nhân.
- Giá thị trường.
- Giá của các cửa hàng tương đương.
- Chất lượng sản phẩm.
- Mức độ sẵn sàng chi trả.

Nếu giá quá cao, NPC có thể không mua.

### Chất lượng sản phẩm

Sản phẩm chất lượng cao có thể khiến NPC chấp nhận giá bán cao hơn.

Nếu chất lượng thấp nhưng giá bán cao, khả năng mua hàng sẽ giảm.

### Nhu cầu và sở thích

NPC chỉ có xu hướng mua những sản phẩm phù hợp với nhu cầu hoặc sở thích của mình.

### Khả năng phục vụ

Nếu cửa hàng quá đông, hết hàng hoặc thời gian chờ quá lâu, NPC có thể rời đi.

### Uy tín cửa hàng

Cửa hàng có lịch sử kinh doanh tốt có thể tăng mức độ tin tưởng và tỷ lệ mua hàng.

## 4. Ví dụ

Một cửa hàng phở nhận được 100 khách NPC tiềm năng trong ngày.

| Kết quả | Số lượng NPC |
|---|---:|
| Tổng khách tiềm năng | 100 |
| Không phù hợp ngân sách | 25 |
| Không hài lòng với giá hoặc chất lượng | 15 |
| Rời đi vì thời gian chờ | 10 |
| Thực hiện mua hàng | 50 |

Như vậy, cửa hàng chỉ có 50 giao dịch tạo doanh thu.

Tỷ lệ chuyển đổi là 50%.

Các số liệu trên chỉ dùng để minh họa gameplay.

## 5. Mô phỏng chiến lược định giá

Giả sử có 100 khách tiềm năng, chi phí sản xuất một bát phở là 15 xu.

| Giá bán | Khách mua | Doanh thu | Lãi gộp |
|---|---:|---:|---:|
| 20 xu | 90 | 1.800 xu | 450 xu |
| 30 xu | 70 | 2.100 xu | 1.050 xu |
| 40 xu | 45 | 1.800 xu | 1.125 xu |
| 60 xu | 15 | 900 xu | 675 xu |
| 100 xu | 2 | 200 xu | 170 xu |

Lãi gộp chưa trừ tiền thuê mặt bằng, nhân viên, marketing và các chi phí vận hành khác.

Ví dụ này cho thấy:

- Giá thấp chưa chắc mang lại lợi nhuận cao.
- Giá cao chưa chắc giúp cửa hàng kiếm nhiều tiền.
- Đông khách chưa chắc kinh doanh hiệu quả.
- Marketing nhiều chưa chắc có lãi.
- Người chơi phải tính toán mức giá tối ưu.

## 6. Hai thuật toán độc lập

Customer Allocation Engine:

Chịu trách nhiệm quyết định NPC sẽ biết đến hoặc ghé thăm cửa hàng nào.

Purchase Decision Engine:

Chịu trách nhiệm quyết định NPC có thực hiện mua hàng hay không.

Hai thuật toán phải tách biệt.

Marketing, random, doanh thu và xu hướng tác động chủ yếu đến cơ hội thu hút khách.

Giá cả, chất lượng, nhu cầu, ngân sách và dịch vụ tác động đến quyết định mua hàng.

## 7. Các chỉ số kinh doanh

Hệ thống cần thống kê:

- Lượng khách tiềm năng.
- Lượng khách ghé thăm.
- Lượng khách thực hiện mua hàng.
- Tỷ lệ chuyển đổi.
- Doanh thu.
- Chi phí nguyên liệu.
- Chi phí vận hành.
- Chi phí marketing.
- Lợi nhuận.
- Giá trị đơn hàng trung bình.
- Mức độ hài lòng.
- Lý do khách không mua.
- Tỷ lệ khách quay lại.

Các dữ liệu này giúp người chơi phân tích tình hình kinh doanh và đưa ra quyết định giống ngoài đời thực.

## 8. Vòng lặp tăng trưởng

Random tạo cơ hội

→ NPC ghé thăm cửa hàng

→ Người chơi phục vụ và định giá hợp lý

→ NPC quyết định mua

→ Cửa hàng tạo ra doanh thu

→ Uy tín và hiệu quả kinh doanh tăng

→ Thuật toán phân phối thêm khách trong tương lai.

Triết lý gameplay:

May mắn mang đến cơ hội, kỹ năng giúp tận dụng cơ hội, chiến lược giúp duy trì thành công.

Người chơi nạp tiền có thể tạo thêm cơ hội kinh doanh nhưng không được đảm bảo thành công.

---

# VI. HIỆN TƯỢNG TỰ NHIÊN VÀ XU HƯỚNG THỰC TẾ

## 1. Hệ thống môi trường

Mô phỏng:

- Nắng.
- Mưa.
- Nhiệt độ.
- Mùa vụ.
- Mùa nước nổi.
- Mùa hoa.
- Địa hình.
- Mùa du lịch.
- Lễ hội địa phương.

Ví dụ:

- Nắng tốt giúp phơi khoai và sản xuất muối.
- Mưa ảnh hưởng đến sản xuất và vận chuyển.
- Thời tiết lạnh làm tăng nhu cầu đồ ăn nóng.
- Mùa du lịch làm tăng nhu cầu dịch vụ.
- Mùa thu hoạch làm thay đổi nguồn cung nguyên liệu.

## 2. Real-world Trend Engine

Thu thập và phân tích dữ liệu từ những nguồn phù hợp:

- Google Trends hoặc nguồn dữ liệu xu hướng được phép sử dụng.
- API thời tiết.
- Tin tức.
- Lịch lễ hội.
- Mùa vụ nông nghiệp.
- Dữ liệu thị trường.
- Dữ liệu hành vi người chơi.

AI có thể hỗ trợ phân tích và xác định những sản phẩm hoặc ngành nghề đang được quan tâm.

Backend chịu trách nhiệm kiểm soát mức độ ảnh hưởng của dữ liệu thực tế lên nền kinh tế game.

---

# VII. KẾT NỐI CƠ SỞ KINH DOANH NGOÀI ĐỜI

## 1. Ý tưởng

Một hộ kinh doanh ngoài đời có thể tham gia game như người chơi bình thường.

Ví dụ, một chủ quán phở ngoài đời có thể:

1. Đăng ký tài khoản.
2. Nhận đất khởi nghiệp.
3. Tham gia học nghề và làm nhiệm vụ.
4. Kiếm xu hoặc nạp tiền.
5. Tìm đúng địa chỉ quán phở của mình trên bản đồ.
6. Thuê mặt bằng tại vị trí tương ứng trong game.
7. Xây dựng cửa hàng.
8. Xác minh cơ sở kinh doanh có thật.
9. Tái tạo không gian cửa hàng.
10. Duy trì hoạt động kinh doanh và gia hạn mặt bằng.

Khi người chơi khác tham quan cửa hàng, họ có thể biết rằng ngoài đời thực tại địa chỉ đó có một cơ sở kinh doanh tương ứng.

Đây là hình thức tăng nhận diện thương hiệu thông qua trải nghiệm game, thay vì chèn banner quảng cáo trực tiếp.

## 2. Cơ chế tạo động lực duy trì

Chủ cơ sở muốn duy trì cửa hàng hoạt động tại vị trí mong muốn thì phải:

- Chơi game kiếm xu.
- Kinh doanh với NPC.
- Cải thiện sản phẩm.
- Quản lý doanh thu.
- Gia hạn tiền thuê mặt bằng.

Hoặc có thể nạp tiền thật để nhận thêm xu.

Động lực của họ không chỉ là phát triển cửa hàng ảo mà còn là mong muốn người chơi khác khám phá và biết đến cơ sở ngoài đời.

Tuy nhiên, cần lưu thông tin xác minh cơ sở thực tế độc lập với quyền thuê mặt bằng ảo để tránh tranh chấp và giảm rủi ro pháp lý.

## 3. Xác minh thương hiệu

- Xác minh cơ sở có tồn tại.
- Xác minh quyền đại diện thương hiệu.
- Kiểm tra địa chỉ.
- Kiểm tra quyền sử dụng hình ảnh và logo.
- Hiển thị trạng thái xác minh.
- Ngăn chặn giả mạo thương hiệu.
- Có cơ chế báo cáo và xử lý tranh chấp.

Không bắt buộc người chơi công khai địa chỉ nhà riêng.

## 4. Phân biệt các lớp dữ liệu

- Geographic Layer: Bản đồ địa lý thực tế.
- Protected Layer: Công trình cố định và khu vực không cho thuê.
- Game Property Layer: Mặt bằng và cửa hàng ảo.
- Verified Business Layer: Thông tin cơ sở kinh doanh thực tế đã xác minh.

Người thuê vị trí ảo không mặc nhiên có quyền đại diện cho thương hiệu thật tại vị trí đó.

## 5. Khám phá cửa hàng

Hệ thống có thể đề xuất:

- Cửa hàng nổi bật.
- Cửa hàng có chất lượng tốt.
- Cửa hàng mới mở.
- Cửa hàng có không gian đẹp.
- Cửa hàng có nhiệm vụ trải nghiệm thú vị.
- Cửa hàng có sản phẩm đang được quan tâm.

Lượt khách NPC và lượt tham quan của người chơi thật phải được thống kê riêng.

NPC không được xem là lượt tiếp cận quảng cáo thực tế.

Không nên tự động dùng lượt NPC được mua bằng xu để tăng thứ hạng hiển thị thương hiệu thật.

---

# VIII. AI TÁI TẠO KHÔNG GIAN KINH DOANH

## 1. Mục tiêu

Cho phép người dùng tải lên hình ảnh cơ sở sản xuất hoặc cửa hàng ngoài đời.

AI sẽ hỗ trợ tái tạo không gian thành đồ họa phù hợp với phong cách game.

Ví dụ:

- Quán phở.
- Quán cà phê.
- Xưởng làm khoai gieo.
- Cơ sở sản xuất nước mắm.
- Cửa hàng đặc sản.
- Xưởng thủ công.

## 2. Quy trình xử lý

Upload hình ảnh

→ Vision AI phân tích hình ảnh

→ Nhận diện đối tượng

→ Scene Planner tạo dữ liệu JSON

→ Asset Resolver tìm game asset phù hợp

→ AI sinh đồ họa còn thiếu

→ Scene Builder dựng không gian

→ Scene Validator kiểm tra bố cục

→ Người dùng chỉnh sửa

→ Kiểm duyệt

→ Xuất bản vào game.

## 3. Các đối tượng AI có thể nhận diện

- Tường.
- Cửa ra vào.
- Bàn ghế.
- Máy móc.
- Quầy thanh toán.
- Kệ trưng bày.
- Biển hiệu.
- Kho hàng.
- Khu vực sản xuất.
- Khu vực phục vụ khách.

## 4. Không gian có khả năng tương tác

AI không chỉ sinh một bức ảnh tĩnh.

AI cần tạo dữ liệu có cấu trúc để Game Engine có thể dựng từng đối tượng riêng biệt.

Mỗi đối tượng có thể chứa:

- ID.
- Loại đối tượng.
- Asset ID.
- Tọa độ.
- Kích thước.
- Góc xoay.
- Collision.
- Trạng thái tương tác.
- Hành động tương ứng.

Ví dụ, máy pha cà phê có thể tương tác để thực hiện nhiệm vụ pha cà phê.

Sân phơi khoai có thể tương tác để thực hiện nhiệm vụ phơi khoai.

## 5. Trình chỉnh sửa không gian

Sau khi AI tạo bố cục, người dùng có thể:

- Kéo thả đồ vật.
- Thay đổi vị trí.
- Xoay đối tượng.
- Thay đổi màu sắc.
- Bổ sung máy móc.
- Thay đổi nội thất.
- Thiết kế biển hiệu.
- Chỉnh sửa lối đi.

Việc tái tạo chỉ cần gần giống thực tế, không bắt buộc chính xác tuyệt đối.

Nên cho phép tải nhiều góc ảnh hoặc cung cấp sơ đồ mặt bằng để cải thiện kết quả.

## 6. User-Generated Content

Hộ kinh doanh và người chơi có thể đóng góp nội dung cho thế giới game.

Nội dung gồm:

- Hình ảnh cửa hàng.
- Không gian sản xuất.
- Câu chuyện làng nghề.
- Kiến thức sản xuất.
- Nhiệm vụ trải nghiệm.
- Thiết kế cửa hàng.
- NPC đại diện chủ cơ sở nếu được đồng ý.

AI hỗ trợ giảm chi phí tạo nội dung, nhưng hệ thống vẫn cần kiểm duyệt trước khi công khai.

---

# IX. CƠ CHẾ GIỮ CHÂN NGƯỜI CHƠI

## 1. Phát triển sự nghiệp

Người chơi bắt đầu từ một mảnh đất miễn phí và phát triển dần:

Học nghề → Sản xuất → Kinh doanh → Kiếm xu → Thuê mặt bằng → Nâng cấp → Mở rộng thương hiệu.

## 2. Thị trường luôn thay đổi

Mỗi ngày có thể xuất hiện:

- Nhu cầu sản phẩm thay đổi.
- Lượng khách NPC biến động.
- Giá nguyên liệu thay đổi.
- Xu hướng mới.
- Mùa vụ mới.
- Tình huống kinh doanh mới.
- Cơ hội mở rộng thị trường.

## 3. Nhiệm vụ và thành tích

- Nhiệm vụ học nghề.
- Nhiệm vụ hằng ngày tùy chọn.
- Nhiệm vụ theo mùa.
- Thành tích kinh doanh.
- Danh hiệu nghệ nhân.
- Danh hiệu doanh nhân.
- Hộ chiếu khám phá Việt Nam.
- Sưu tầm công thức.
- Sưu tầm địa danh.

## 4. Tương tác cộng đồng

- Kết bạn.
- Tham quan cửa hàng.
- Khám phá cơ sở sản xuất của người khác.
- Hội chợ đặc sản.
- Sự kiện cộng đồng.
- Bảng xếp hạng.
- Đánh giá trải nghiệm trong game.
- Chia sẻ thiết kế cửa hàng.
- Hợp tác thực hiện nhiệm vụ.

Các chức năng giao dịch tài sản giữa người chơi chỉ được bổ sung khi có căn cứ pháp lý phù hợp.

## 5. Nguyên tắc cân bằng game

- Người chơi miễn phí vẫn có cơ hội phát triển.
- Random luôn duy trì cơ hội đồng đều.
- Nạp tiền không đảm bảo doanh thu.
- Không để cửa hàng lớn thống trị vĩnh viễn.
- Marketing chỉ tạo cơ hội thu hút khách.
- Chất lượng và giá cả quyết định khả năng bán hàng.
- Người chơi có thể kinh doanh thua lỗ.
- Có cơ chế phục hồi khi kinh doanh thất bại.
- Không xóa toàn bộ tài sản chỉ vì người chơi nghỉ chơi.
- Người chơi quay lại vì có mục tiêu và lựa chọn kinh doanh mới, không chỉ vì sợ mất tài sản.

---

# X. MÔ HÌNH DOANH THU

Game hoạt động theo mô hình Free-to-play.

Người chơi có thể chơi miễn phí và phát triển bằng xu kiếm được.

Nguồn doanh thu dự kiến:

- Nạp tiền thật để nhận xu.
- Nhu cầu thuê và gia hạn mặt bằng.
- Nhu cầu marketing thu hút NPC.
- Dịch vụ AI tái tạo không gian.
- Vật phẩm trang trí.
- Nâng cấp cửa hàng.
- Thiết kế nhân vật và đồ họa.
- Các dịch vụ bổ sung trong game.

Thuê đất và marketing bằng xu là cơ chế tiêu hao tiền game, không trực tiếp tạo doanh thu bằng VNĐ nếu người chơi sử dụng xu kiếm được.

Doanh thu thực tế phát sinh khi người dùng mua xu hoặc dịch vụ hợp lệ.

Mục tiêu dài hạn là tạo ra một cộng đồng người chơi đủ lớn để các hộ kinh doanh thấy có giá trị khi xây dựng và duy trì cửa hàng tương ứng ngoài đời.

Mức giá nạp tiền cần được nghiên cứu và thử nghiệm, với định hướng chi phí dễ tiếp cận đối với các hộ kinh doanh nhỏ.

---

# XI. CÔNG NGHỆ PHÁT TRIỂN

## 1. Frontend

- React.
- TypeScript.
- Vite.
- Tailwind CSS.
- Zustand.
- Axios.

Nhiệm vụ:

- Xây dựng giao diện website.
- Quản lý tài khoản.
- Hiển thị dữ liệu kinh doanh.
- Quản lý cửa hàng.
- Kết nối API.
- Quản lý trạng thái giao diện.

## 2. Game Engine

- Phaser.js.
- Tiled Map Editor.
- Texture Atlas.
- Sprite Sheet.

Nhiệm vụ:

- Xây dựng game 2D.
- Điều khiển nhân vật.
- Animation.
- Collision.
- Hiển thị NPC.
- Xây dựng mini-game.
- Tương tác đối tượng.
- Hiển thị không gian cửa hàng.

## 3. GIS và bản đồ

- MapLibre GL JS.
- OpenStreetMap.
- Geofabrik.
- Osmium.
- osm2pgsql.
- PostGIS.
- GeoPandas.
- Shapely.
- QGIS.
- H3 (nếu cần chia vùng địa lý).

Nhiệm vụ:

- Hiển thị bản đồ Việt Nam.
- Import dữ liệu địa lý.
- Phân loại đất.
- Tìm kiếm vị trí.
- Quản lý tọa độ.
- Kiểm tra chồng lấn.
- Tạo lô đất ảo.
- Khóa công trình công cộng.
- Kiểm tra quyền thuê.

OpenStreetMap không phải bản đồ địa chính chính thức. Cần kiểm tra tính đầy đủ, chủ quyền lãnh thổ, giấy phép dữ liệu và chính sách sử dụng dịch vụ bản đồ.

## 4. Backend

- Python.
- FastAPI.
- Pydantic.
- SQLAlchemy Async.
- Alembic.
- REST API.
- WebSocket.

Nhiệm vụ:

- Xử lý toàn bộ logic game.
- Quản lý tiền tệ.
- Quản lý người chơi.
- Quản lý đất đai.
- Quản lý sản xuất.
- Quản lý NPC.
- Quản lý thị trường.
- Quản lý nhiệm vụ.
- Điều phối AI.
- Kiểm tra giao dịch.
- Chống gian lận.

## 5. Database

- PostgreSQL.
- PostGIS.
- Redis.

PostgreSQL lưu dữ liệu nghiệp vụ.

PostGIS lưu và xử lý dữ liệu không gian.

Redis sử dụng cho cache, hàng đợi và trạng thái tạm thời.

## 6. Mô phỏng NPC và nền kinh tế

- Python.
- NumPy.
- Pandas.
- Weighted Random Algorithm.
- Finite State Machine.
- Behavior Tree.
- Weighted Scoring Algorithm.
- Probability Model.
- Rule-based System.

Các thuật toán chính:

- Phân phối NPC ngẫu nhiên đồng đều.
- Phân phối NPC theo hiệu quả kinh doanh.
- Phân phối NPC theo xu hướng.
- Phân phối NPC theo marketing.
- Thuật toán quyết định mua hàng.
- Thuật toán mô phỏng cung cầu.
- Thuật toán thay đổi giá.
- Thuật toán đánh giá uy tín.
- Thuật toán khách hàng quay lại.

Giai đoạn đầu không cần huấn luyện Machine Learning.

Sau khi có đủ dữ liệu, có thể nghiên cứu:

- Scikit-learn.
- XGBoost.
- Recommendation System.
- Time Series Forecasting.

## 7. AI

- Vision LLM: Gemini hoặc GPT đa phương thức.
- Image Generation API.
- OpenCV.
- Pillow.
- LangGraph nếu pipeline đủ phức tạp.
- Langfuse.
- RAG cho NPC cung cấp kiến thức nghề nghiệp.

Nhiệm vụ:

- Phân tích ảnh thực tế.
- Nhận diện đồ vật.
- Tạo dữ liệu bố cục.
- Sinh game asset.
- Hỗ trợ tạo NPC.
- Hỗ trợ tạo nhiệm vụ.
- Phân tích xu hướng thực tế.
- Hỗ trợ kiểm duyệt nội dung.

Không sử dụng LLM cho từng NPC hoặc từng giao dịch. Các hành vi thông thường nên được xử lý bằng thuật toán để giảm chi phí và độ trễ.

## 8. Background Processing

- Celery.
- Redis.
- Celery Beat.

Nhiệm vụ:

- Cập nhật thị trường theo chu kỳ.
- Phân phối khách hàng.
- Xử lý tác vụ sản xuất.
- Kiểm tra thời hạn thuê đất.
- Cập nhật xu hướng.
- Điều phối tác vụ tạo ảnh AI.
- Tổng hợp thống kê kinh doanh.

## 9. Infrastructure

- Docker.
- Docker Compose.
- Nginx.
- MinIO hoặc S3.
- Git.
- GitHub.
- CI/CD.
- CDN khi mở rộng.

---

# XII. KIẾN TRÚC HỆ THỐNG

Giai đoạn đầu sử dụng Modular Monolith.

Không cần triển khai Microservices ngay từ đầu.

Frontend gồm React, MapLibre và Phaser.

- MapLibre quản lý bản đồ địa lý bằng kinh độ, vĩ độ.
- Phaser quản lý không gian tương tác bằng tọa độ X, Y.
- React quản lý giao diện và dữ liệu nghiệp vụ.

Hai hệ thống bản đồ và game được kết nối thông qua:

- location_id.
- property_id.
- business_id.
- scene_id.

Backend FastAPI được chia thành các module:

**World Engine**

Quản lý bản đồ, công trình cố định, vùng địa lý và môi trường.

**Land Management Engine**

Quản lý lô đất, cấp đất, thuê đất, gia hạn và giá thuê.

**Career Engine**

Quản lý nghề nghiệp, nhiệm vụ, kỹ năng và công thức.

**Production Engine**

Quản lý nguyên liệu, thiết bị, chế biến và chất lượng sản phẩm.

**Business Engine**

Quản lý cửa hàng, giá bán, nhân viên, chi phí và lợi nhuận.

**Economy Engine**

Quản lý tiền tệ, cung cầu, thị trường và lạm phát.

**Customer Allocation Engine**

Phân phối khách hàng NPC theo random, hiệu quả kinh doanh, xu hướng và marketing.

**Purchase Decision Engine**

Quản lý quyết định mua hàng dựa trên giá cả, chất lượng, ngân sách, nhu cầu và khả năng phục vụ.

**Real-world Trend Engine**

Thu thập và phân tích xu hướng ngoài đời thực.

**AI Scene Engine**

Tái tạo không gian từ hình ảnh thực tế.

**Brand Verification Engine**

Xác minh cơ sở kinh doanh và quyền đại diện thương hiệu.

**Community Engine**

Quản lý tương tác cộng đồng và nội dung người dùng.

**Payment & Wallet Engine**

Quản lý nạp tiền, xu, lịch sử giao dịch và nguồn gốc giao dịch.

**Compliance & Admin Engine**

Quản lý kiểm duyệt, giới hạn độ tuổi, chống gian lận và các yêu cầu tuân thủ pháp luật.

---

# XIII. CẤU TRÚC BACKEND ĐỀ XUẤT

    backend/
    ├── app/
    │   ├── core/
    │   ├── database/
    │   ├── modules/
    │   │   ├── authentication/
    │   │   ├── player/
    │   │   ├── world/
    │   │   ├── land/
    │   │   ├── wallet/
    │   │   ├── payment/
    │   │   ├── career/
    │   │   ├── quest/
    │   │   ├── production/
    │   │   ├── inventory/
    │   │   ├── business/
    │   │   ├── economy/
    │   │   ├── customer/
    │   │   │   ├── customer_generator.py
    │   │   │   ├── random_allocator.py
    │   │   │   ├── revenue_allocator.py
    │   │   │   ├── trend_allocator.py
    │   │   │   ├── marketing_allocator.py
    │   │   │   ├── purchase_decision.py
    │   │   │   ├── customer_satisfaction.py
    │   │   │   └── customer_retention.py
    │   │   ├── market/
    │   │   ├── marketing/
    │   │   ├── trend/
    │   │   ├── weather/
    │   │   ├── brand/
    │   │   ├── ai_scene/
    │   │   ├── community/
    │   │   ├── compliance/
    │   │   └── admin/
    │   ├── workers/
    │   └── main.py
    ├── migrations/
    ├── tests/
    └── requirements.txt

Đây là cấu trúc định hướng, chưa phải cấu trúc mã nguồn bắt buộc.

---

# XIV. CÁC VẤN ĐỀ PHÁP LÝ ĐÃ THẢO LUẬN

## 1. Tiền tệ trong game

Định hướng hiện tại là nền kinh tế ảo khép kín.

- Tiền thật chuyển thành xu.
- Xu chỉ phục vụ hoạt động trong game.
- Không đổi xu ngược lại thành tiền thật.
- Không dùng xu mua hàng hóa thật.
- Không chuyển xu trực tiếp giữa người chơi.
- Kinh doanh chủ yếu với NPC và hệ thống.

Cần đối chiếu Điều 57 Nghị định 147/2024/NĐ-CP và các văn bản sửa đổi còn hiệu lực tại thời điểm phát hành.

Chưa khẳng định mô hình được phép triển khai thương mại nếu chưa hoàn thành thủ tục và thẩm định cần thiết.

## 2. NPC và thuật toán kinh doanh

Các cơ chế random, phân phối theo doanh thu, xu hướng, đánh giá giá cả và quyết định mua hàng là những hoạt động mô phỏng kinh tế.

Việc sử dụng xu để marketing cần được thiết kế như một tính năng hỗ trợ gameplay, không phải đặt cược hoặc nhận thưởng có giá trị ngoài game.

## 3. Thương hiệu thực tế

Việc xác minh cơ sở có thật không nhất thiết đồng nghĩa với việc bán quảng cáo.

Tuy nhiên, nếu tiền thuê mặt bằng hoặc marketing ảnh hưởng đến khả năng thương hiệu thật được tiếp cận bởi người chơi khác thì vẫn cần thẩm định theo quy định quảng cáo.

Đây là vấn đề chưa được kết luận pháp lý chính thức.

## 4. Bản đồ

- Đảm bảo thể hiện đúng chủ quyền lãnh thổ Việt Nam.
- Kiểm tra dữ liệu địa giới hành chính.
- Tuân thủ giấy phép sử dụng dữ liệu.
- Không mô phỏng chi tiết khu vực nhạy cảm.
- Không đánh đồng quyền thuê đất ảo với quyền sử dụng đất thật.

## 5. AI và dữ liệu cá nhân

- Đảm bảo quyền sử dụng hình ảnh.
- Bảo vệ thông tin cá nhân.
- Không sử dụng trái phép logo hoặc thương hiệu.
- Kiểm duyệt nội dung AI tạo ra.
- Có cơ chế xóa và chỉnh sửa dữ liệu.
- Kiểm tra điều kiện gửi dữ liệu đến dịch vụ AI nước ngoài.

## 6. Phát hành game

Cần xác định loại hình game, thực hiện thủ tục phát hành tương ứng, tuân thủ các quy định về người chơi chưa thành niên, thanh toán, thuế và bảo vệ người tiêu dùng.

Các vấn đề pháp lý trên cần được kiểm tra lại trước khi phát hành thương mại.

---

# XV. LỘ TRÌNH PHÁT TRIỂN

## Giai đoạn 1 – World & Land

- Khởi tạo dự án.
- Hiển thị bản đồ Việt Nam.
- Import dữ liệu bản đồ.
- Phân loại công trình.
- Khóa khu vực công cộng.
- Tạo lô đất.
- Cấp đất khởi nghiệp.
- Thuê mặt bằng bằng xu.
- Quản lý thời hạn thuê.

## Giai đoạn 2 – Game Engine

- Tạo nhân vật.
- Điều khiển nhân vật.
- Di chuyển trong không gian 2D.
- Xây dựng cửa hàng.
- Tương tác đồ vật.
- Tạo NPC cơ bản.
- Lưu trạng thái không gian.

## Giai đoạn 3 – Học nghề và sản xuất

Chọn nghề làm khoai gieo Hải Ninh làm nội dung thử nghiệm đầu tiên.

- Tạo khu vực học nghề.
- Tạo NPC hướng dẫn.
- Tạo nhiệm vụ.
- Tạo mini-game sản xuất.
- Quản lý nguyên liệu.
- Đánh giá chất lượng.
- Mở khóa kỹ năng và công thức.

## Giai đoạn 4 – Customer & Business Engine

- Sinh khách hàng NPC.
- Random đồng đều.
- Phân phối theo hiệu quả kinh doanh.
- Định giá sản phẩm.
- Quyết định mua hàng.
- Tính doanh thu.
- Tính chi phí.
- Tính lợi nhuận.
- Đánh giá mức độ hài lòng.
- Cập nhật uy tín.

## Giai đoạn 5 – Market & Trend

- Mô phỏng cung cầu.
- Cập nhật giá nguyên liệu.
- Thời tiết.
- Xu hướng.
- Mùa vụ.
- Marketing bằng xu.
- Các tình huống kinh doanh động.

## Giai đoạn 6 – AI Virtual Store

- Upload hình ảnh.
- Vision AI.
- Scene Planner.
- Asset Library.
- Scene Builder.
- Scene Validator.
- Trình chỉnh sửa.
- Xuất bản cửa hàng.

## Giai đoạn 7 – Brand & Community

- Xác minh thương hiệu.
- Liên kết địa chỉ ngoài đời.
- Tham quan cửa hàng.
- Kết bạn.
- Hội chợ.
- Nội dung do người dùng đóng góp.
- Bảng khám phá địa điểm.

## Giai đoạn 8 – Thương mại hóa

- Nạp tiền thật.
- Quản lý giao dịch.
- Kiểm thử nền kinh tế.
- Chống gian lận.
- Hoàn thiện yêu cầu pháp lý.
- Triển khai dịch vụ thương mại phù hợp.

---

# XVI. PHẠM VI MVP

Phiên bản đầu tiên chỉ cần tập trung vào một khu vực và một nghề.

Các chức năng MVP:

- Đăng ký và đăng nhập.
- Bản đồ địa lý.
- Phân loại công trình cơ bản.
- Cấp đất khởi nghiệp miễn phí.
- Thuê mặt bằng bằng xu.
- Điều khiển nhân vật.
- Học nghề làm khoai gieo.
- Mini-game sản xuất.
- Xây dựng cửa hàng.
- Quản lý nguyên liệu và kho.
- Định giá sản phẩm.
- Phân phối NPC ngẫu nhiên.
- NPC đánh giá và quyết định mua hàng.
- Tính doanh thu, chi phí và lợi nhuận.
- Phân phối khách theo hiệu quả kinh doanh.
- Lưu tiến trình.

Chưa cần triển khai ngay:

- Multiplayer quy mô lớn.
- AI tái tạo toàn bộ không gian.
- Tất cả địa phương Việt Nam.
- Hàng trăm nghề nghiệp.
- Nạp tiền thật.
- Giao dịch giữa người chơi.
- Thương mại điện tử.

Mục tiêu của MVP là kiểm chứng vòng lặp gameplay có thực sự hấp dẫn hay không.

---

# XVII. ĐỊNH HƯỚNG CỐT LÕI ĐÃ THỐNG NHẤT

1. Game giải trí là mục tiêu chính.
2. Sử dụng bản đồ Việt Nam thực tế.
3. Khởi tạo trước các công trình công cộng và khu vực không cho thuê.
4. Mỗi người chơi được cấp một mảnh đất miễn phí.
5. Các mặt bằng bổ sung phải thuê bằng xu.
6. Chỉ sử dụng một loại tiền game.
7. Có thể kiếm xu hoặc nạp tiền thật thành xu.
8. Muốn học nghề phải hoàn thành nhiệm vụ.
9. Kinh doanh với khách hàng NPC.
10. Luôn duy trì cơ chế random đồng đều.
11. Hiệu quả kinh doanh giúp thu hút thêm khách.
12. Xu hướng thực tế ảnh hưởng đến nhu cầu thị trường.
13. Có thể sử dụng xu để marketing thu hút NPC.
14. Thu hút khách không đồng nghĩa với bán được hàng.
15. NPC phải đánh giá giá cả, chất lượng và ngân sách trước khi mua.
16. Người chơi phải quản lý lợi nhuận và chiến lược kinh doanh.
17. Hộ kinh doanh có thể mở cửa hàng tại vị trí tương ứng ngoài đời.
18. Có cơ chế xác minh cơ sở kinh doanh thực tế.
19. AI hỗ trợ tái tạo không gian từ hình ảnh.
20. Người chơi có thể tự chỉnh sửa và đóng góp nội dung.
21. Không quy đổi xu thành tiền thật.
22. Không triển khai giao dịch tài sản trực tiếp giữa người chơi khi chưa có căn cứ pháp lý phù hợp.
23. Các tính năng thương mại cần được thẩm định trước khi phát hành.

Tầm nhìn của dự án là xây dựng một nền kinh tế Việt Nam thu nhỏ trong game, nơi người chơi có thể khám phá văn hóa, học nghề, khởi nghiệp, cạnh tranh bằng năng lực kinh doanh và phát triển thương hiệu.

Điểm khác biệt của game nằm ở sự kết hợp giữa bản đồ thực tế, nghề truyền thống, mô phỏng kinh tế, hành vi khách hàng, xu hướng ngoài đời và AI tái tạo cơ sở kinh doanh.

Triết lý cuối cùng:

May mắn tạo ra cơ hội. Tiền tạo ra khả năng đầu tư. Kiến thức và chiến lược kinh doanh mới quyết định thành công.