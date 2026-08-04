# ============================================================
#  entities/player.py  —  Jugador con sprites y animaciones
# ============================================================

import pygame
from entities.base_entity import BaseEntity
from entities.inventory import Inventory
from entities.character_class import CharacterClass, get_class
from core.progression import LevelSystem
from core.animator import Animator
from settings import (
    PLAYER_SPEED, PLAYER_HP, PLAYER_ATTACK, PLAYER_SIZE,
    ATTACK_RANGE, ATTACK_COOLDOWN,
    COLOR_HP_BAR, COLOR_HP_BG, COLOR_TEXT
)


class Player(BaseEntity):

    def __init__(self, x: int, y: int, meta=None, class_id: str = "warrior"):
        self.char_class: CharacterClass = get_class(class_id)

        meta_hp     = meta.get_bonus_hp()    if meta else 0
        meta_attack = meta.get_bonus_attack() if meta else 0
        meta_speed  = meta.get_bonus_speed()  if meta else 0.0

        base_hp     = PLAYER_HP     + self.char_class.HP_MOD     + meta_hp
        base_attack = PLAYER_ATTACK + self.char_class.ATTACK_MOD + meta_attack
        base_speed  = PLAYER_SPEED  + self.char_class.SPEED_MOD  + meta_speed

        super().__init__(
            x=x, y=y,
            width=PLAYER_SIZE, height=PLAYER_SIZE,
            hp=max(30, base_hp),
            attack=max(5, base_attack),
            color=self.char_class.COLOR,
            name=self.char_class.NAME,
        )
        self.base_speed      = max(1.0, base_speed)
        self.base_attack     = max(5, base_attack)
        self.attack_cooldown = max(150, ATTACK_COOLDOWN + self.char_class.COOLDOWN_MOD)

        self.inventory  = Inventory(meta)
        self.leveling   = LevelSystem()

        self._attack_timer  = 0
        self.is_attacking   = False
        self._attack_flash  = 0
        self._levelup_timer = 0
        self._moving        = False
        self._last_effective_max_hp = self.effective_max_hp

        # Animador
        self.animator = Animator("player", class_id)

    # ----------------------------------------------------------
    # Stats
    # ----------------------------------------------------------
    @property
    def total_attack(self) -> int:
        return self.base_attack + self.inventory.total_stats().attack

    @property
    def total_speed(self) -> float:
        return max(1.0, self.base_speed + self.inventory.total_stats().speed)

    @property
    def effective_max_hp(self) -> int:
        return self.hp_max + self.inventory.total_stats().hp

    # ----------------------------------------------------------
    # Update
    # ----------------------------------------------------------
    def update(self, dt: int, room_rect: pygame.Rect) -> None:
        self._sync_effective_hp()
        self._moving = self._handle_movement(room_rect)
        self._tick_timers(dt)
        self.char_class.update(dt)
        self._update_animation(dt)
        ups = self.leveling.pop_level_ups()
        if ups:
            self._levelup_timer = 2000

    def _sync_effective_hp(self) -> None:
        """Aplica al HP actual los cambios de equipo que alteran el máximo."""
        effective_max = self.effective_max_hp
        if effective_max != self._last_effective_max_hp:
            self.hp = max(0, min(effective_max,
                                 self.hp + effective_max - self._last_effective_max_hp))
            self._last_effective_max_hp = effective_max

    def _handle_movement(self, room_rect: pygame.Rect) -> bool:
        keys = pygame.key.get_pressed()
        dx = dy = 0
        if keys[pygame.K_w] or keys[pygame.K_UP]:    dy -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:  dy += 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:  dx -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: dx += 1
        if dx != 0 and dy != 0:
            dx *= 0.707
            dy *= 0.707
        spd = self.total_speed
        self.rect.x += int(dx * spd)
        self.rect.y += int(dy * spd)
        self.rect.clamp_ip(room_rect)
        return dx != 0 or dy != 0

    def _tick_timers(self, dt: int) -> None:
        if self._attack_timer > 0:
            self._attack_timer = max(0, self._attack_timer - dt)
        if self._attack_flash > 0:
            self._attack_flash = max(0, self._attack_flash - dt)
            self.is_attacking  = self._attack_flash > 0
        if self._levelup_timer > 0:
            self._levelup_timer = max(0, self._levelup_timer - dt)

    def _update_animation(self, dt: int) -> None:
        if self.is_attacking:
            self.animator.play("attack")
        elif self._moving:
            self.animator.play("walk")
        else:
            self.animator.play("idle")
        self.animator.update(dt)

    # ----------------------------------------------------------
    # Ataque
    # ----------------------------------------------------------
    def try_attack(self, enemies: list) -> int:
        if self._attack_timer > 0:
            return 0
        target   = None
        min_dist = ATTACK_RANGE
        for enemy in enemies:
            if not enemy.is_alive():
                continue
            d = self.distance_to(enemy)
            if d < min_dist:
                min_dist = d
                target   = enemy
        if target is None:
            return 0
        dmg = self.total_attack
        target.take_damage(dmg)
        self._attack_timer = self.attack_cooldown
        self._attack_flash = 120
        self.is_attacking  = True
        return dmg

    def use_special(self, enemies: list, room_rect: pygame.Rect) -> str | None:
        return self.char_class.use_special(self, enemies, room_rect)

    # ----------------------------------------------------------
    # Dibujo con sprite
    # ----------------------------------------------------------
    def draw(self, surface: pygame.Surface) -> None:
        if not self.alive:
            return
        frame = self.animator.current_frame
        # Centra el sprite sobre el rect
        surface.blit(frame, self.rect.topleft)
        # Flash de ataque
        if self.is_attacking:
            flash = pygame.Surface(self.rect.size, pygame.SRCALPHA)
            flash.fill((255, 255, 160, 80))
            surface.blit(flash, self.rect.topleft)

    # ----------------------------------------------------------
    # HUD
    # ----------------------------------------------------------
    def draw_hud(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        sw = surface.get_width()
        sh = surface.get_height()

        cls_lbl = font.render(
            f"{self.char_class.NAME}  Nv {self.leveling.level}",
            True, self.char_class.COLOR)
        surface.blit(cls_lbl, (20, sh - 80))

        bar_w, bar_h = 200, 14
        x, y = 20, sh - 62
        eff_max = self.effective_max_hp
        ratio   = min(1.0, max(0, self.hp / eff_max))
        pygame.draw.rect(surface, COLOR_HP_BG,  (x, y, bar_w, bar_h), border_radius=4)
        pygame.draw.rect(surface, COLOR_HP_BAR, (x, y, int(bar_w * ratio), bar_h), border_radius=4)
        hp_lbl = font.render(f"HP  {self.hp} / {eff_max}", True, COLOR_TEXT)
        surface.blit(hp_lbl, (x + bar_w + 10, y))

        xp_y = y + 18
        pygame.draw.rect(surface, (30, 20, 50), (x, xp_y, bar_w, 8), border_radius=4)
        pygame.draw.rect(surface, (120, 80, 200),
                         (x, xp_y, int(bar_w * self.leveling.xp_ratio), 8), border_radius=4)
        xp_lbl = font.render(
            f"XP {self.leveling.xp}/{self.leveling.xp_next}"
            + (f"  [{self.leveling.skill_points} pts]" if self.leveling.skill_points else ""),
            True, (160, 120, 220))
        surface.blit(xp_lbl, (x + bar_w + 10, xp_y))

        stats = self.inventory.total_stats()
        lines = [
            f"ATK  {self.base_attack} + {stats.attack}",
            f"SPD  {self.base_speed:.1f} + {stats.speed:.1f}",
            f"HP+  {stats.hp}",
        ]
        for i, line in enumerate(lines):
            lbl = font.render(line, True, (180, 170, 130))
            surface.blit(lbl, (sw - 140, sh - 58 + i * 16))

        for i, sp in enumerate(self.inventory.set_progress()):
            txt   = f"{sp['name'][:16]}  {sp['owned']}/{sp['total']}"
            color = (220, 180, 40) if sp["complete"] else (140, 130, 100)
            lbl   = font.render(txt, True, color)
            surface.blit(lbl, (20, sh - 98 - i * 16))

        self.char_class.draw_special_hud(surface, font)

        if self._levelup_timer > 0:
            msg = font.render(f"¡NIVEL {self.leveling.level}!", True, (220, 200, 80))
            surface.blit(msg, (sw // 2 - msg.get_width() // 2, sh // 2 - 70))
