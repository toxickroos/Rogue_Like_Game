# ============================================================
#  entities/enemy.py  —  Enemigo con sprites y animaciones
# ============================================================

import pygame
from entities.base_entity import BaseEntity
from core.animator import Animator
from settings import (
    ENEMY_SPEED, ENEMY_HP, ENEMY_ATTACK, ENEMY_SIZE,
    COLOR_ENEMY, ENEMY_AGGRO_DIST, ATTACK_COOLDOWN
)


class Enemy(BaseEntity):

    def __init__(self, x, y, enemy_id="oni", hp=ENEMY_HP, attack=ENEMY_ATTACK,
                 speed=ENEMY_SPEED, color=COLOR_ENEMY, name="Enemigo"):
        super().__init__(x=x, y=y, width=ENEMY_SIZE, height=ENEMY_SIZE,
                         hp=hp, attack=attack, color=color, name=name)
        self.enemy_id        = enemy_id
        self.speed           = speed
        self.aggro_dist      = ENEMY_AGGRO_DIST
        self._attack_timer   = 0
        self.attack_cooldown = ATTACK_COOLDOWN + 200
        self.xp              = 0
        self._moving         = False
        self.animator        = Animator("enemies", enemy_id)

    def update(self, dt, player, room_rect):
        if not self.alive:
            return
        self._tick_timers(dt)
        dist = self.distance_to(player)
        self._moving = dist <= self.aggro_dist
        if self._moving:
            self._move_towards(player, room_rect)
        if dist <= self.rect.width:
            self._try_attack(player)
        self._update_animation(dt)

    def _move_towards(self, player, room_rect):
        dx = player.cx - self.cx
        dy = player.cy - self.cy
        dist = (dx**2 + dy**2) ** 0.5
        if dist == 0:
            return
        self.rect.x += int(dx / dist * self.speed)
        self.rect.y += int(dy / dist * self.speed)
        self.rect.clamp_ip(room_rect)

    def _try_attack(self, player):
        if self._attack_timer > 0:
            return
        player.take_damage(self.attack)
        self._attack_timer = self.attack_cooldown

    def _tick_timers(self, dt):
        if self._attack_timer > 0:
            self._attack_timer = max(0, self._attack_timer - dt)

    def _update_animation(self, dt):
        self.animator.play("walk" if self._moving else "idle")
        self.animator.update(dt)

    def draw(self, surface):
        if not self.alive:
            return
        surface.blit(self.animator.current_frame, self.rect.topleft)
        self.draw_hp_bar(surface)
