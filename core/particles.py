# ============================================================
#  core/particles.py  —  Efectos de partículas
#  Golpes, level up, drops, muerte de enemigos
# ============================================================

import pygame
import random
import math


class Particle:
    """Partícula individual con física simple."""

    def __init__(self, x, y, color, vx=0.0, vy=0.0,
                 life=400, size=4, gravity=0.0, fade=True):
        self.x      = float(x)
        self.y      = float(y)
        self.color  = color
        self.vx     = vx
        self.vy     = vy
        self.life   = life        # ms de vida total
        self._max   = life
        self.size   = size
        self.gravity = gravity
        self.fade   = fade
        self.alive  = True

    def update(self, dt: int) -> None:
        self.life -= dt
        if self.life <= 0:
            self.alive = False
            return
        self.vy  += self.gravity * dt * 0.001
        self.x   += self.vx * dt * 0.06
        self.y   += self.vy * dt * 0.06

    def draw(self, surface: pygame.Surface) -> None:
        if not self.alive:
            return
        ratio = max(0, self.life / self._max)
        size  = max(1, int(self.size * ratio))
        if self.fade:
            alpha = int(255 * ratio)
            s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*self.color, alpha), (size, size), size)
            surface.blit(s, (int(self.x) - size, int(self.y) - size))
        else:
            pygame.draw.circle(surface, self.color,
                               (int(self.x), int(self.y)), size)


class ParticleSystem:
    """
    Gestiona todas las partículas activas de la escena.
    Llama emit_*() para añadir efectos y update/draw cada frame.
    """

    def __init__(self):
        self._particles: list[Particle] = []

    # ----------------------------------------------------------
    # Update y draw
    # ----------------------------------------------------------
    def update(self, dt: int) -> None:
        for p in self._particles:
            p.update(dt)
        self._particles = [p for p in self._particles if p.alive]

    def draw(self, surface: pygame.Surface) -> None:
        for p in self._particles:
            p.draw(surface)

    # ----------------------------------------------------------
    # Efectos predefinidos
    # ----------------------------------------------------------
    def emit_hit(self, x: int, y: int, color=(220, 80, 80)) -> None:
        """Chispazo al golpear un enemigo."""
        for _ in range(8):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(1.5, 4.0)
            self._particles.append(Particle(
                x=x, y=y, color=color,
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed,
                life=random.randint(180, 320),
                size=random.randint(2, 5),
            ))

    def emit_death(self, x: int, y: int, color=(180, 60, 60)) -> None:
        """Explosión al morir un enemigo."""
        for _ in range(20):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(2.0, 6.0)
            self._particles.append(Particle(
                x=x, y=y, color=color,
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed,
                life=random.randint(300, 600),
                size=random.randint(3, 7),
                gravity=0.5,
            ))

    def emit_levelup(self, x: int, y: int) -> None:
        """Explosión dorada de level up."""
        for _ in range(30):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(1.0, 5.0)
            self._particles.append(Particle(
                x=x, y=y,
                color=random.choice([(255, 220, 60), (255, 255, 120), (220, 160, 20)]),
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed - 2,   # sube más que baja
                life=random.randint(500, 900),
                size=random.randint(3, 6),
                gravity=-0.2,  # flota un poco
            ))

    def emit_drop(self, x: int, y: int, rarity: str) -> None:
        """Destello al caer un ítem."""
        color_map = {
            "comun":      (180, 180, 180),
            "inusual":    (80,  200,  80),
            "raro":       (80,  140, 255),
            "epico":      (180,  60, 255),
            "legendario": (255, 200,  40),
        }
        color = color_map.get(rarity, (200, 200, 200))
        for _ in range(12):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(0.5, 2.5)
            self._particles.append(Particle(
                x=x, y=y, color=color,
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed - 1,
                life=random.randint(400, 700),
                size=random.randint(2, 4),
            ))

    def emit_special(self, x: int, y: int, color=(140, 80, 255)) -> None:
        """Efecto al activar habilidad especial."""
        for _ in range(25):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(2.0, 7.0)
            self._particles.append(Particle(
                x=x, y=y, color=color,
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed,
                life=random.randint(250, 500),
                size=random.randint(3, 8),
                gravity=-0.1,
            ))
