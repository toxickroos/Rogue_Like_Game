# ============================================================
#  entities/projectile.py  —  Proyectiles
#  Usados por jefes y enemigos a distancia
# ============================================================

import pygame
import math


class Projectile:
    """
    Proyectil que viaja en línea recta y daña al jugador al impactar.
    """

    def __init__(self, x: int, y: int,
                 target_x: int, target_y: int,
                 damage: int,
                 speed: float  = 4.0,
                 color: tuple  = (220, 120, 40),
                 radius: int   = 6,
                 lifetime: int = 3000):   # ms antes de desaparecer
        self.x      = float(x)
        self.y      = float(y)
        self.damage = damage
        self.color  = color
        self.radius = radius
        self.life   = lifetime
        self.alive  = True
        self.hit    = False

        # Dirección normalizada hacia el objetivo
        dx = target_x - x
        dy = target_y - y
        dist = max(1, math.hypot(dx, dy))
        self.vx = dx / dist * speed
        self.vy = dy / dist * speed

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(
            int(self.x) - self.radius,
            int(self.y) - self.radius,
            self.radius * 2,
            self.radius * 2,
        )

    # ----------------------------------------------------------
    # Update
    # ----------------------------------------------------------
    def update(self, dt: int, player_rect: pygame.Rect,
               room_rect: pygame.Rect) -> bool:
        """
        Devuelve True si impactó al jugador este frame.
        """
        if not self.alive:
            return False

        self.life -= dt
        if self.life <= 0:
            self.alive = False
            return False

        self.x += self.vx * dt * 0.06
        self.y += self.vy * dt * 0.06

        # Choca con paredes
        if not room_rect.collidepoint(int(self.x), int(self.y)):
            self.alive = False
            return False

        # Colisión con el jugador
        if self.rect.colliderect(player_rect):
            self.alive = False
            self.hit   = True
            return True

        return False

    # ----------------------------------------------------------
    # Dibujo
    # ----------------------------------------------------------
    def draw(self, surface: pygame.Surface) -> None:
        if not self.alive:
            return
        # Núcleo brillante
        pygame.draw.circle(surface, self.color,
                           (int(self.x), int(self.y)), self.radius)
        # Borde oscuro
        pygame.draw.circle(surface, (0, 0, 0),
                           (int(self.x), int(self.y)), self.radius, 1)
        # Estela
        ratio = max(0.2, self.life / 3000)
        trail_color = (*self.color, int(120 * ratio))
        trail = pygame.Surface((self.radius * 4, self.radius * 4), pygame.SRCALPHA)
        pygame.draw.circle(trail, trail_color,
                           (self.radius * 2, self.radius * 2), self.radius)
        surface.blit(trail,
                     (int(self.x) - self.radius * 2,
                      int(self.y) - self.radius * 2))
