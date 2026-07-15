# ============================================================
#  entities/boss.py  —  Jefe con fases y proyectiles
#  Hereda de Enemy, añade fases, patrones y barra de HP grande
# ============================================================

import pygame
import math
import random
from entities.enemy import Enemy
from entities.projectile import Projectile
from settings import ATTACK_COOLDOWN


class Boss(Enemy):
    """
    Jefe con hasta 3 fases.
    Cada fase cambia velocidad, agresividad y patrón de ataque.
    """

    def __init__(self, x: int, y: int,
                 enemy_id: str, hp: int, attack: int,
                 speed: float, color: tuple, name: str,
                 total_phases: int = 2):

        super().__init__(x=x, y=y, enemy_id=enemy_id,
                         hp=hp, attack=attack, speed=speed,
                         color=color, name=name)

        self.total_phases   = total_phases
        self.current_phase  = 1
        self._projectiles:  list[Projectile] = []

        # Timers de patrones
        self._melee_timer   = 0
        self._ranged_timer  = 0
        self._special_timer = 0
        self._enrage_flash  = 0   # parpadeo al cambiar de fase

        # Cooldowns base (se reducen en fases posteriores)
        self._melee_cd   = ATTACK_COOLDOWN + 300
        self._ranged_cd  = 1800
        self._special_cd = 5000

    # ----------------------------------------------------------
    # Umbral de HP para cambio de fase
    # ----------------------------------------------------------
    def _phase_threshold(self, phase: int) -> float:
        """HP% al que se activa la siguiente fase."""
        if self.total_phases == 2:
            return 0.5 if phase == 1 else 0.0
        # 3 fases
        return {1: 0.66, 2: 0.33}.get(phase, 0.0)

    # ----------------------------------------------------------
    # Update principal
    # ----------------------------------------------------------
    def update(self, dt: int, player, room_rect: pygame.Rect) -> None:
        if not self.alive:
            return

        self._tick_all(dt)
        self._check_phase_change()
        self._update_animation(dt)

        dist = self.distance_to(player)

        # Movimiento
        if dist <= self.aggro_dist:
            self._move_towards(player, room_rect)

        # Melee
        if dist <= self.rect.width + 10:
            self._melee_attack(player)

        # Proyectiles a distancia
        if dist <= 320:
            self._ranged_attack(player)

        # Patrón especial por fase
        if dist <= 400:
            self._special_pattern(player, room_rect)

        # Update proyectiles
        for proj in self._projectiles:
            hit = proj.update(dt, player.rect, room_rect)
            if hit:
                player.take_damage(proj.damage)

        self._projectiles = [p for p in self._projectiles if p.alive]

        if self._enrage_flash > 0:
            self._enrage_flash = max(0, self._enrage_flash - dt)

    # ----------------------------------------------------------
    # Cambio de fase
    # ----------------------------------------------------------
    def _check_phase_change(self) -> None:
        if self.current_phase >= self.total_phases:
            return
        ratio = self.hp / self.hp_max
        threshold = self._phase_threshold(self.current_phase)
        if ratio <= threshold:
            self.current_phase  += 1
            self._enrage_flash   = 1200
            # Acelera cooldowns en cada fase
            self._melee_cd   = max(200, self._melee_cd   - 150)
            self._ranged_cd  = max(600, self._ranged_cd  - 300)
            self._special_cd = max(2000, self._special_cd - 800)
            # Recupera un poco de HP al cambiar de fase
            heal = int(self.hp_max * 0.08)
            self.hp = min(self.hp_max, self.hp + heal)

    # ----------------------------------------------------------
    # Ataques
    # ----------------------------------------------------------
    def _melee_attack(self, player) -> None:
        if self._melee_timer > 0:
            return
        player.take_damage(self.attack)
        self._melee_timer = self._melee_cd

    def _ranged_attack(self, player) -> None:
        if self._ranged_timer > 0:
            return
        # Fase 1: 1 proyectil | Fase 2: 3 | Fase 3: 5 (abanico)
        count = {1: 1, 2: 3, 3: 5}.get(self.current_phase, 1)
        self._fire_spread(player, count)
        self._ranged_timer = self._ranged_cd

    def _fire_spread(self, player, count: int) -> None:
        """Dispara `count` proyectiles en abanico hacia el jugador."""
        base_angle = math.atan2(
            player.cy - self.cy, player.cx - self.cx)
        spread = math.radians(20)
        for i in range(count):
            offset = (i - count // 2) * spread
            angle  = base_angle + offset
            tx = self.cx + math.cos(angle) * 100
            ty = self.cy + math.sin(angle) * 100
            self._projectiles.append(Projectile(
                x=int(self.cx), y=int(self.cy),
                target_x=int(tx), target_y=int(ty),
                damage=int(self.attack * 0.6),
                speed=3.5 + self.current_phase * 0.5,
                color=self.color,
                radius=6,
            ))

    def _special_pattern(self, player, room_rect: pygame.Rect) -> None:
        if self._special_timer > 0:
            return
        self._special_timer = self._special_cd

        if self.current_phase == 1:
            self._pattern_circle(count=6)
        elif self.current_phase == 2:
            self._pattern_circle(count=10)
            self._dash_towards(player, room_rect)
        elif self.current_phase == 3:
            self._pattern_spiral(count=12)
            self._dash_towards(player, room_rect)

    def _pattern_circle(self, count: int) -> None:
        """Dispara proyectiles en círculo completo."""
        for i in range(count):
            angle = (math.tau / count) * i
            tx = self.cx + math.cos(angle) * 50
            ty = self.cy + math.sin(angle) * 50
            self._projectiles.append(Projectile(
                x=int(self.cx), y=int(self.cy),
                target_x=int(tx), target_y=int(ty),
                damage=int(self.attack * 0.5),
                speed=3.0,
                color=self.color,
                radius=5,
            ))

    def _pattern_spiral(self, count: int) -> None:
        """Dispara proyectiles en espiral con velocidades variadas."""
        for i in range(count):
            angle = (math.tau / count) * i
            tx = self.cx + math.cos(angle) * 60
            ty = self.cy + math.sin(angle) * 60
            self._projectiles.append(Projectile(
                x=int(self.cx), y=int(self.cy),
                target_x=int(tx), target_y=int(ty),
                damage=int(self.attack * 0.55),
                speed=2.5 + (i % 3) * 0.8,
                color=self.color,
                radius=5,
            ))

    def _dash_towards(self, player, room_rect: pygame.Rect) -> None:
        """Embestida rápida hacia el jugador."""
        dx = player.cx - self.cx
        dy = player.cy - self.cy
        dist = max(1, math.hypot(dx, dy))
        dash = min(dist * 0.6, 80)
        self.rect.x += int(dx / dist * dash)
        self.rect.y += int(dy / dist * dash)
        self.rect.clamp_ip(room_rect)

    # ----------------------------------------------------------
    # Timers
    # ----------------------------------------------------------
    def _tick_all(self, dt: int) -> None:
        for attr in ("_melee_timer", "_ranged_timer", "_special_timer"):
            val = getattr(self, attr)
            if val > 0:
                setattr(self, attr, max(0, val - dt))
        if self._attack_timer > 0:
            self._attack_timer = max(0, self._attack_timer - dt)

    # ----------------------------------------------------------
    # Dibujo — sprite + barra de HP grande + indicador de fase
    # ----------------------------------------------------------
    def draw(self, surface: pygame.Surface) -> None:
        if not self.alive:
            return

        # Flash de cambio de fase
        if self._enrage_flash > 0:
            flash = pygame.Surface(self.rect.inflate(20, 20).size, pygame.SRCALPHA)
            alpha = int(200 * (self._enrage_flash / 1200))
            flash.fill((255, 255, 80, alpha))
            surface.blit(flash, self.rect.inflate(20, 20).topleft)

        # Sprite
        surface.blit(self.animator.current_frame, self.rect.topleft)

        # Proyectiles
        for proj in self._projectiles:
            proj.draw(surface)

    def draw_boss_hud(self, surface: pygame.Surface,
                      font: pygame.font.Font) -> None:
        """Barra de HP grande del jefe en la parte superior."""
        sw   = surface.get_width()
        bar_w, bar_h = 400, 18
        x    = sw // 2 - bar_w // 2
        y    = 28

        # Fondo
        pygame.draw.rect(surface, (40, 15, 15), (x, y, bar_w, bar_h), border_radius=5)
        # Vida
        ratio = max(0, self.hp / self.hp_max)
        phase_colors = {1: (200, 60, 60), 2: (220, 130, 30), 3: (200, 40, 180)}
        bar_color = phase_colors.get(self.current_phase, (200, 60, 60))
        pygame.draw.rect(surface, bar_color,
                         (x, y, int(bar_w * ratio), bar_h), border_radius=5)
        pygame.draw.rect(surface, (0, 0, 0), (x, y, bar_w, bar_h), 2, border_radius=5)

        # Nombre y fase
        label = font.render(
            f"{self.name}  —  Fase {self.current_phase}/{self.total_phases}"
            f"  {self.hp}/{self.hp_max}",
            True, (230, 220, 200))
        surface.blit(label, (sw // 2 - label.get_width() // 2, y - 16))
