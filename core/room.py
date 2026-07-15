# ============================================================
#  core/room.py  —  Sala con tiles decorativos por mundo
# ============================================================

import pygame
from pathlib import Path
from settings import (
    TILE_SIZE, ROOM_COLS, ROOM_ROWS, WALL_THICKNESS,
    COLOR_FLOOR, COLOR_WALL, SCREEN_W, SCREEN_H
)

TILES_DIR = Path(__file__).parent.parent / "assets" / "tiles"


class Room:

    def __init__(self, world: str = "japon"):
        self.world  = world
        self.width  = ROOM_COLS * TILE_SIZE
        self.height = ROOM_ROWS * TILE_SIZE
        self.origin_x = (SCREEN_W - self.width)  // 2
        self.origin_y = (SCREEN_H - self.height) // 2

        inner_x = self.origin_x + WALL_THICKNESS * TILE_SIZE
        inner_y = self.origin_y + WALL_THICKNESS * TILE_SIZE
        inner_w = self.width  - 2 * WALL_THICKNESS * TILE_SIZE
        inner_h = self.height - 2 * WALL_THICKNESS * TILE_SIZE
        self.room_rect = pygame.Rect(inner_x, inner_y, inner_w, inner_h)

        self.grid    = self._build_grid()
        self._tiles  = self._load_tiles()
        self._surface = self._render()

    def _build_grid(self):
        grid = []
        for row in range(ROOM_ROWS):
            line = []
            for col in range(ROOM_COLS):
                is_wall = (
                    row < WALL_THICKNESS or
                    row >= ROOM_ROWS - WALL_THICKNESS or
                    col < WALL_THICKNESS or
                    col >= ROOM_COLS - WALL_THICKNESS
                )
                line.append(1 if is_wall else 0)
            grid.append(line)
        return grid

    def _load_tiles(self) -> dict:
        """Carga tiles PNG del mundo actual. Fallback a color sólido."""
        tiles = {}
        for kind in ("floor", "wall"):
            path = TILES_DIR / f"{kind}_{self.world}.png"
            if path.exists():
                img = pygame.image.load(str(path)).convert()
                tiles[kind] = pygame.transform.scale(img, (TILE_SIZE, TILE_SIZE))
            else:
                surf = pygame.Surface((TILE_SIZE, TILE_SIZE))
                surf.fill(COLOR_FLOOR if kind == "floor" else COLOR_WALL)
                tiles[kind] = surf
        return tiles

    def _render(self) -> pygame.Surface:
        surf = pygame.Surface((self.width, self.height))
        for row in range(ROOM_ROWS):
            for col in range(ROOM_COLS):
                tile = self._tiles["wall" if self.grid[row][col] else "floor"]
                surf.blit(tile, (col * TILE_SIZE, row * TILE_SIZE))
        return surf

    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(self._surface, (self.origin_x, self.origin_y))

    def spawn_positions(self, count: int) -> list[tuple[int, int]]:
        margin = (WALL_THICKNESS + 1) * TILE_SIZE
        positions = [
            (self.origin_x + margin, self.origin_y + margin),
            (self.origin_x + self.width  - margin - TILE_SIZE, self.origin_y + margin),
            (self.origin_x + margin, self.origin_y + self.height - margin - TILE_SIZE),
            (self.origin_x + self.width  - margin - TILE_SIZE,
             self.origin_y + self.height - margin - TILE_SIZE),
            (self.origin_x + self.width  // 2, self.origin_y + margin),
            (self.origin_x + self.width  // 2,
             self.origin_y + self.height - margin - TILE_SIZE),
        ]
        return positions[:count]
