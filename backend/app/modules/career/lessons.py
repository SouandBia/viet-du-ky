from app.core.errors import reject
from app.database.session import one, query
from app.modules.wallet.service import post

QUEST_VERSION = 1
LESSONS = (
    (
        "Tìm hiểu nguyên liệu",
        "Chọn củ lành, không dập để dễ chế biến.",
        "Khoai nguyên vẹn",
        "Khoai dập",
    ),
    ("Thu hoạch khoai", "Dùng dụng cụ làm tơi đất quanh củ.", "Nới đất", "Giật thân"),
    (
        "Chuẩn bị khoai",
        "Rửa sạch đất cát trước khi luộc.",
        "Rửa sạch",
        "Giữ nguyên đất",
    ),
    (
        "Luộc khoai",
        "Kiểm tra khoai chín trước khi thái.",
        "Kiểm tra độ chín",
        "Thái ngay khi còn sống",
    ),
    ("Thái khoai", "Lát gần bằng nhau giúp phơi đều.", "Thái đều", "Thái độ dày tùy ý"),
    (
        "Phơi khoai",
        "Xếp cách nhau cho không khí lưu thông.",
        "Rải thoáng",
        "Chồng khít",
    ),
    (
        "Kiểm tra chất lượng",
        "Kiểm tra độ khô và tình trạng lát khoai.",
        "Kiểm tra từng mẻ",
        "Bỏ qua kiểm tra",
    ),
    (
        "Đóng gói",
        "Đóng gói sau khi kiểm tra thành phẩm.",
        "Gói thành phẩm đạt yêu cầu",
        "Gói chung mọi thứ",
    ),
)


async def progress(db, player):
    row = await one(
        db,
        "SELECT step FROM careers WHERE player_id=:player AND quest_version=:version",
        player=player,
        version=QUEST_VERSION,
    )
    return row.step if row else 0


async def complete(db, player, step: int, choice: int):
    if step != await progress(db, player) + 1:
        raise reject("quest_order")
    if choice != (step - 1) % 2:
        raise reject("wrong_lesson_answer", 422)
    await query(
        db,
        """
        INSERT INTO careers VALUES (:player,:version,:step)
        ON CONFLICT(player_id,quest_version) DO UPDATE SET step=excluded.step
    """,
        player=player,
        version=QUEST_VERSION,
        step=step,
    )
    if step == len(LESSONS):
        await post(db, player, 20, "quest", f"khoai-gieo-v{QUEST_VERSION}")
    return {"step": step, "xp": step * 10, "unlocked": step == len(LESSONS)}


def lesson_cards():
    output = []
    for index, (title, lesson, correct, incorrect) in enumerate(LESSONS):
        choices = [correct, incorrect] if index % 2 == 0 else [incorrect, correct]
        output.append({"title": title, "lesson": lesson, "choices": choices})
    return output
