# Bắt đầu với Codex

1. Giải nén ZIP vào thư mục dự án mới `viet-du-ky/` (giữ cả thư mục ẩn `.agents`). Mở đúng thư mục này bằng VS Code.
2. Mở Codex và gửi: “Đọc toàn bộ CODEX_BUILD_PROMPT.md và PROJECT_SPEC.md, kiểm tra .agents/skills/, sau đó thực hiện theo prompt. Bắt đầu từ P0, ưu tiên MVP chạy được. Không chỉ lập kế hoạch. Cập nhật docs/PROGRESS.md sau từng phase.”
3. Nếu Codex chưa nhận diện skill, yêu cầu đọc trực tiếp file SKILL.md liên quan và mở lại phiên khi cần. Các skill này được tự viết, chỉ chứa Markdown; chưa được chạy thử trên Codex hoặc trên repository ứng dụng. Không có mã tải từ bên ngoài, hook hay script thực thi trong bộ starter.
4. Sau khi Codex tạo `.env.example`, điền secret vào `.env` theo README; không gửi secret vào chat, không commit `.env`. Không cần API trả phí để chạy MVP mock/fixture. Chỉ bật tích hợp thật sau khi đã kiểm tra.
5. Khi đổi session, đọc `docs/PROGRESS.md`, `docs/DECISIONS.md`, `docs/ROADMAP.md` và `docs/RESUME_CODEX.md` để tiếp tục. Những file này sẽ được Codex tạo khi thực hiện prompt.

Bộ này là tài liệu khởi tạo và skills, không phải ứng dụng đã build. Các nguồn GitHub trong prompt chỉ là ứng viên để Codex đánh giá; chưa tải, chạy hoặc kiểm định chúng trong bộ này.
