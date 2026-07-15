# ============================================================
#  entities/combat.py  —  Sistema de combate con partículas
# ============================================================

import random
from entities.drop import Drop
from entities.data_loader import DataLoader
from core.particles import ParticleSystem


class CombatLog:
    MAX_ENTRIES = 5
    def __init__(self):
        self._entries = []
    def add(self, message):
        self._entries.append(message)
        if len(self._entries) > self.MAX_ENTRIES:
            self._entries.pop(0)
    def entries(self):
        return list(self._entries)


class CombatSystem:

    def __init__(self, player, enemies, meta=None):
        self.player   = player
        self.enemies  = enemies
        self.drops    = []
        self.log      = CombatLog()
        self.kills    = 0
        self.gold_earned = 0
        self._loader  = DataLoader.get()
        self._meta    = meta
        self.particles = ParticleSystem()

    def update(self, dt, room_rect):
        for enemy in self.enemies:
            enemy.update(dt, self.player, room_rect)
        self._process_deaths()
        self._update_drops(dt)
        self._check_pickups()
        self.particles.update(dt)

    def _process_deaths(self):
        alive = []
        for enemy in self.enemies:
            if enemy.is_alive():
                alive.append(enemy)
            else:
                self.kills += 1
                self._reward_player(enemy)
                self._generate_drop(enemy)
                self.particles.emit_death(
                    enemy.rect.centerx, enemy.rect.centery, enemy.color)
        self.enemies = alive

    def _reward_player(self, enemy):
        xp_mult = self._meta.get_xp_multiplier() if self._meta else 1.0
        xp_gain = int(enemy.xp * xp_mult)
        leveled = self.player.leveling.add_xp(xp_gain)
        gold    = max(1, enemy.xp // 5)
        self.gold_earned += gold
        msg = f"+{xp_gain} XP  +{gold} oro"
        if leveled:
            msg += f"  → Nivel {self.player.leveling.level}!"
            self.particles.emit_levelup(
                self.player.rect.centerx, self.player.rect.centery)
        self.log.add(msg)

    def _generate_drop(self, enemy):
        enemy_data = self._loader.get_enemy(enemy.enemy_id)
        if enemy_data is None:
            return
        drop_bonus = self._meta.get_drop_bonus() if self._meta else 0.0
        if random.random() > enemy_data.drop_chance + drop_bonus:
            return
        candidates = [
            self._loader._items[iid]
            for iid in enemy_data.drop_table
            if iid in self._loader._items
        ]
        if not candidates:
            return
        weights = [
            self._loader._rarities[it.rarity]["drop_weight"]
            for it in candidates
        ]
        item = random.choices(candidates, weights=weights, k=1)[0]
        drop = Drop(enemy.rect.centerx, enemy.rect.centery, item)
        self.drops.append(drop)
        self.particles.emit_drop(enemy.rect.centerx, enemy.rect.centery, item.rarity)
        self.log.add(f"¡Cayó: {item.name} [{item.rarity}]!")

    def _update_drops(self, dt):
        for drop in self.drops:
            drop.update(dt)

    def _check_pickups(self):
        remaining = []
        for drop in self.drops:
            if drop.is_near(self.player.rect):
                if self.player.inventory.pick_up(drop.item):
                    drop.picked = True
                    self.log.add(f"Recogido: {drop.item.name}")
            if not drop.picked:
                remaining.append(drop)
        self.drops = remaining

    def player_attack(self):
        dmg = self.player.try_attack(self.enemies)
        if dmg > 0:
            self.log.add(f"Golpe: -{dmg} HP")
            # Partícula de golpe en el enemigo más cercano
            for enemy in self.enemies:
                if enemy.is_alive():
                    self.particles.emit_hit(
                        enemy.rect.centerx, enemy.rect.centery)
                    break

    def player_special(self, room_rect):
        msg = self.player.use_special(self.enemies, room_rect)
        if msg:
            self.log.add(msg)
            self.particles.emit_special(
                self.player.rect.centerx, self.player.rect.centery,
                self.player.char_class.COLOR)
        return msg

    def player_is_dead(self):
        return not self.player.is_alive()

    def all_enemies_dead(self):
        return len(self.enemies) == 0

    def get_enemies(self):
        return self.enemies
