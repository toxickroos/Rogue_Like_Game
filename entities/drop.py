# ============================================================
#  entities/drop.py  —  Ítem caído en el suelo
#  Se crea cuando un enemigo muere y suelta algo
# ============================================================

import pygame
from entities.data_loader import ItemData

RARITY_COLORS = {
    "comun":      (180, 180, 180),
    "inusual":    (80,  180,  80),
    "raro":       (80,  120, 220),
    "epico":      (160,  60, 220),
    "legendario": (220, 160,  20),
}

PICKUP_RADIUS = 32   # píxeles para recoger automáticamente


class Drop:
    """Representa un ítem en el suelo esperando ser recogido."""

    SIZE = 16

    def __init__(self, x: int, y: int, item: ItemData):
        self.item    = item
        self.rect    = pygame.Rect(x - self.SIZE // 2, y - self.SIZE // 2,
                                   self.SIZE, self.SIZE)
        self.color   = RARITY_COLORS.get(item.rarity, (200, 200, 200))
        self.picked  = False
        self._pulse  = 0.0      # animación de pulso
        self._dir    = 1

    # ----------------------------------------------------------
    # Update — animación de pulso
    # ----------------------------------------------------------
    def update(self, dt: int) -> None:
        self._pulse += 0.003 * dt * self._dir
        if self._pulse >= 1.0:
            self._dir = -1
        elif self._pulse <= 0.0:
            self._dir = 1

    # ----------------------------------------------------------
    # Dibujo — cuadrado con borde del color de rareza
    # ----------------------------------------------------------
    def draw(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        if self.picked:
            return

        # Pulso: agranda/achica ligeramente el rect visual
        offset = int(self._pulse * 3)
        draw_rect = self.rect.inflate(offset, offset)

        # Fondo oscuro
        pygame.draw.rect(surface, (20, 20, 20), draw_rect, border_radius=3)
        # Borde de rareza
        pygame.draw.rect(surface, self.color, draw_rect, width=2, border_radius=3)

        # Inicial del slot encima
        initial = self.item.slot[0].upper()
        label   = font.render(initial, True, self.color)
        surface.blit(label, (
            draw_rect.centerx - label.get_width()  // 2,
            draw_rect.centery - label.get_height() // 2,
        ))

    # ----------------------------------------------------------
    # Check de proximidad con el jugador
    # ----------------------------------------------------------
    def is_near(self, player_rect: pygame.Rect) -> bool:
        dx = self.rect.centerx - player_rect.centerx
        dy = self.rect.centery - player_rect.centery
        return (dx * dx + dy * dy) ** 0.5 <= PICKUP_RADIUS
