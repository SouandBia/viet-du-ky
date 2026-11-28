from app.modules.career.lessons import lesson_cards
from app.modules.production.service import quality


def test_quality_tracks_processing_accuracy():
    assert quality(75, 0, 0) == 83
    assert quality(75, -2, -3) == 67
    assert quality(0, 90, 20) == 10


def test_lesson_sequence_has_eight_steps():
    assert len(lesson_cards()) == 8
    assert lesson_cards()[1]["choices"][1] == "Nới đất"
