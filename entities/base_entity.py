# ============================================================
#  entities/base_entity.py  —  Clase padre de todas las entidades
#  Jugador, enemigos y jefes heredan de aquí
# ============================================================

import pygame
from settings import (
    COLOR_HP_BAR, COLOR_HP_BG, COLOR_TEXT
)


class BaseEntity:
    """
    Atributos y métodos comunes a toda entidad del juego.
    No se instancia directamente — sirve como base.
    """

    def __init__(self, x: int, y: int, width: int, height: int,
                 hp: int, attack: int, color: tuple, name: str = "Entidad"):
        # --- Posición y tamaño ---
        self.rect   = pygame.Rect(x, y, width, height)

        # --- Estadísticas de combate ---
        self.hp_max = hp
        self.hp     = hp
        self.attack = attack
        self.alive  = True

        # --- Visual ---
        self.color  = color          # color temporal hasta tener sprites
        self.name   = name

    # ----------------------------------------------------------
    # Posición (centro, útil para cálculos de distancia)
    # ----------------------------------------------------------
    @property
    def cx(self) -> float:
        return self.rect.centerx

    @property
    def cy(self) -> float:
        return self.rect.centery

    # ----------------------------------------------------------
    # Vida
    # ----------------------------------------------------------
    def take_damage(self, amount: int) -> None:
        """Recibe daño. Marca como muerto si llega a 0."""
        self.hp = max(0, self.hp - amount)
        if self.hp == 0:
            self.alive = False

    def heal(self, amount: int) -> None:
        """Cura sin superar el máximo de HP."""
        self.hp = min(self.hp_max, self.hp + amount)

    def is_alive(self) -> bool:
        return self.alive

    # ----------------------------------------------------------
    # Distancia a otra entidad (centro a centro)
    # ----------------------------------------------------------
    def distance_to(self, other: "BaseEntity") -> float:
        dx = self.cx - other.cx
        dy = self.cy - other.cy
        return (dx * dx + dy * dy) ** 0.5

    # ----------------------------------------------------------
    # Update — las subclases sobreescriben esto
    # ----------------------------------------------------------
    def update(self, *args, **kwargs) -> None:
        pass

    # ----------------------------------------------------------
    # Dibujo del sprite temporal (rectángulo de color)
    # ----------------------------------------------------------
    def draw(self, surface: pygame.Surface) -> None:
        if not self.alive:
            return
        pygame.draw.rect(surface, self.color, self.rect, border_radius=4)

        # Borde sutil para que destaque sobre el suelo
        pygame.draw.rect(surface, (0, 0, 0), self.rect, width=1, border_radius=4)

    # ----------------------------------------------------------
    # Barra de HP flotante sobre la entidad
    # ----------------------------------------------------------
    def draw_hp_bar(self, surface: pygame.Surface,
                    bar_w: int = 36, bar_h: int = 5,
                    offset_y: int = 6) -> None:
        """
        Dibuja una barra de vida pequeña encima del sprite.
        offset_y: cuántos píxeles sobre el borde superior del rect.
        """
        if not self.alive:
            return

        ratio   = self.hp / self.hp_max
        bar_x   = self.rect.centerx - bar_w // 2
        bar_y   = self.rect.top - offset_y - bar_h

        # Fondo
        pygame.draw.rect(surface, COLOR_HP_BG,
                         (bar_x, bar_y, bar_w, bar_h), border_radius=2)
        # Vida actual
        if ratio > 0:
            pygame.draw.rect(surface, COLOR_HP_BAR,
                             (bar_x, bar_y, int(bar_w * ratio), bar_h),
                             border_radius=2)

    # ----------------------------------------------------------
    # Nombre flotante (útil para debug y jefes)
    # ----------------------------------------------------------
    def draw_name(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        if not self.alive:
            return
        label = font.render(self.name, True, COLOR_TEXT)
        x = self.rect.centerx - label.get_width() // 2
        y = self.rect.top - 20
        surface.blit(label, (x, y))
