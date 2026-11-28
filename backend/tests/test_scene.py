import pytest
from pydantic import ValidationError

from app.modules.world.scene import ENTRANCE, HOME, WORKSHOP, Layout, SceneObject


def test_workshop_interacts_in_local_coordinates():
    layout = WORKSHOP.render("test-scene", 0)
    assert layout["entrance"] == ENTRANCE
    assert layout["objects"][0]["interaction"] == "lesson"
    assert HOME.render("starter-1", 0)["objects"][0]["collision"]


@pytest.mark.parametrize("x,y", [(2, 9), (18, 1)])
def test_bad_position(x, y):
    with pytest.raises(ValidationError):
        Layout(objects=[SceneObject(id="bench", asset_id="bench", x=x, y=y)])


def test_entrance_must_remain_open():
    with pytest.raises(ValidationError):
        Layout(
            objects=[
                SceneObject(id=str(i), asset_id="crate", x=x, y=y)
                for i, (x, y) in enumerate([(1, 9), (3, 9), (2, 8), (2, 10)])
            ]
        )
