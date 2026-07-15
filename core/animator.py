# ============================================================
#  core/animator.py  —  Sistema de animación con spritesheets
#  Carga, recorta y anima frames de PNG
# ============================================================

import pygame
from pathlib import Path

SPRITES_DIR = Path(__file__).parent.parent / "assets" / "sprites"
FRAME_SIZE  = 32
ANIM_SPEED  = 120   # ms por frame


class Animation:
    """Una animación: lista de frames y su timer."""

    def __init__(self, frames: list[pygame.Surface], speed_ms: int = ANIM_SPEED):
        self.frames    = frames
        self.speed     = speed_ms
        self._timer    = 0
        self._index    = 0

    def update(self, dt: int) -> None:
        self._timer += dt
        if self._timer >= self.speed:
            self._timer  = 0
            self._index  = (self._index + 1) % len(self.frames)

    @property
    def current(self) -> pygame.Surface:
        return self.frames[self._index]

    def reset(self) -> None:
        self._timer = 0
        self._index = 0


class Animator:
    """
    Gestiona múltiples animaciones para una entidad.
    Uso:
        animator = Animator("player", "warrior")
        animator.play("walk")
        animator.update(dt)
        surface.blit(animator.current_frame, rect)
    """

    def __init__(self, category: str, name: str):
        """
        category : "player" | "enemies"
        name     : "warrior" | "oni" | etc.
        """
        self._anims:   dict[str, Animation] = {}
        self._current: str = "idle"
        self._load(category, name)

    # ----------------------------------------------------------
    # Carga spritesheets disponibles
    # ----------------------------------------------------------
    def _load(self, category: str, name: str) -> None:
        folder = SPRITES_DIR / category
        for png in folder.glob(f"{name}_*.png"):
            anim_name = png.stem.replace(f"{name}_", "")
            sheet     = pygame.image.load(str(png)).convert_alpha()
            frames    = self._slice(sheet)
            if frames:
                self._anims[anim_name] = Animation(frames)

        # Fallback si no hay sprites
        if not self._anims:
            fallback = pygame.Surface((FRAME_SIZE, FRAME_SIZE), pygame.SRCALPHA)
            pygame.draw.rect(fallback, (200, 200, 200), fallback.get_rect(), border_radius=4)
            self._anims["idle"] = Animation([fallback])

    def _slice(self, sheet: pygame.Surface) -> list[pygame.Surface]:
        """Recorta el spritesheet en frames individuales."""
        frames = []
        cols   = sheet.get_width() // FRAME_SIZE
        for i in range(cols):
            frame = sheet.subsurface(
                pygame.Rect(i * FRAME_SIZE, 0, FRAME_SIZE, FRAME_SIZE))
            frames.append(frame)
        return frames

    # ----------------------------------------------------------
    # Control de animación
    # ----------------------------------------------------------
    def play(self, anim_name: str) -> None:
        """Cambia a la animación indicada (si existe y no es la actual)."""
        if anim_name not in self._anims:
            anim_name = "idle"   # fallback
        if anim_name != self._current:
            self._current = anim_name
            self._anims[anim_name].reset()

    def update(self, dt: int) -> None:
        if self._current in self._anims:
            self._anims[self._current].update(dt)

    # ----------------------------------------------------------
    # Frame actual (listo para blit)
    # ----------------------------------------------------------
    @property
    def current_frame(self) -> pygame.Surface:
        return self._anims[self._current].current

    def has(self, anim_name: str) -> bool:
        return anim_name in self._anims
