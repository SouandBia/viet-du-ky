from collections import deque
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

WIDTH, HEIGHT = 20, 12
ENTRANCE = (2, 9)
Asset = Literal["mentor", "counter", "dryer", "crate", "planter", "bench"]
FIXED = {
    "mentor": (1, 1, True, "lesson"),
    "counter": (3, 1, True, "shop"),
    "dryer": (2, 2, True, "production"),
    "crate": (1, 1, True, None),
    "planter": (1, 1, True, None),
    "bench": (2, 1, True, None),
}


class SceneObject(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    id: str = Field(pattern=r"^[a-z0-9-]{1,32}$")
    asset_id: Asset
    x: int = Field(ge=1, lt=WIDTH - 1)
    y: int = Field(ge=1, lt=HEIGHT - 1)
    rotation: Literal[0, 90, 180, 270] = 0

    def tiles(self) -> set[tuple[int, int]]:
        w, h, _, _ = FIXED[self.asset_id]
        if self.rotation in (90, 270):
            w, h = h, w
        return {(self.x + x, self.y + y) for x in range(w) for y in range(h)}


def neighbors(x: int, y: int):
    return {(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)}


class Layout(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    schema_version: Literal[1] = 1
    objects: list[SceneObject] = Field(max_length=30)

    @model_validator(mode="after")
    def validate_layout(self):
        interior = {(x, y) for x in range(1, WIDTH - 1) for y in range(1, HEIGHT - 1)}
        occupied: set[tuple[int, int]] = set()
        ids: set[str] = set()
        for obj in self.objects:
            tiles = obj.tiles()
            if (
                obj.id in ids
                or not tiles <= interior
                or ENTRANCE in tiles
                or tiles & occupied
            ):
                raise ValueError("scene_overlap_or_bounds")
            ids.add(obj.id)
            occupied |= tiles
        reachable = {ENTRANCE}
        queue = deque([ENTRANCE])
        while queue:
            for tile in neighbors(*queue.popleft()) & (interior - occupied - reachable):
                reachable.add(tile)
                queue.append(tile)
        if len(reachable) < 12:
            raise ValueError("scene_entrance_blocked")
        for obj in self.objects:
            if FIXED[obj.asset_id][3] and not any(
                neighbors(*tile) & reachable for tile in obj.tiles()
            ):
                raise ValueError("scene_unreachable_interaction")
        return self

    def render(self, scene_id: str, version: int):
        output = self.model_dump()
        for obj in output["objects"]:
            w, h, collision, interaction = FIXED[obj["asset_id"]]
            if obj["rotation"] in (90, 270):
                w, h = h, w
            obj.update(
                type=obj["asset_id"],
                width=w,
                height=h,
                collision=collision,
                interaction=interaction,
            )
        return {
            **output,
            "id": scene_id,
            "version": version,
            "width": WIDTH,
            "height": HEIGHT,
            "entrance": ENTRANCE,
        }


WORKSHOP = Layout(
    objects=[
        SceneObject(id="mentor", asset_id="mentor", x=4, y=8),
        SceneObject(id="counter", asset_id="counter", x=9, y=3),
        SceneObject(id="dryer", asset_id="dryer", x=13, y=6),
        SceneObject(id="crate", asset_id="crate", x=7, y=4),
        SceneObject(id="planter", asset_id="planter", x=15, y=9),
    ]
)
HOME = Layout(
    objects=[
        SceneObject(id="counter", asset_id="counter", x=8, y=4),
        SceneObject(id="planter", asset_id="planter", x=12, y=4),
    ]
)
