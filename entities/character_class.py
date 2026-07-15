# ============================================================
#  entities/character_class.py  —  Clases de personaje
#  Guerrero, Arquero, Monje, Hechicero
#  Cada clase define: stats, habilidad activa y especial
# ============================================================

import pygame
import math
from settings import SCREEN_W, SCREEN_H


# ============================================================
#  Clase base
# ============================================================

class CharacterClass:
    """
    Define los modificadores de stats y habilidades de una clase.
    El Player la instancia y delega el movimiento especial aquí.
    """

    ID         = "base"
    NAME       = "Base"
    COLOR      = (200, 200, 200)
    DESCRIPTION = ""

    # Modificadores sobre los stats base del Player
    HP_MOD     = 0      # HP extra
    ATTACK_MOD = 0      # Ataque extra
    SPEED_MOD  = 0.0    # Velocidad extra
    COOLDOWN_MOD = 0    # ms menos de cooldown de ataque (negativo = más rápido)

    # Habilidad especial
    SPECIAL_NAME     = "Sin especial"
    SPECIAL_COOLDOWN = 5000   # ms

    def __init__(self):
        self._special_timer = 0

    # ----------------------------------------------------------
    # Tick de cooldowns — llamado cada frame
    # ----------------------------------------------------------
    def update(self, dt: int) -> None:
        if self._special_timer > 0:
            self._special_timer = max(0, self._special_timer - dt)

    # ----------------------------------------------------------
    # Habilidad especial — las subclases la sobreescriben
    # ----------------------------------------------------------
    def use_special(self, player, enemies: list, room_rect: pygame.Rect) -> str | None:
        """
        Ejecuta el movimiento especial.
        Devuelve un mensaje para el log, o None si está en cooldown.
        """
        if self._special_timer > 0:
            return None
        self._special_timer = self.SPECIAL_COOLDOWN
        return self._apply_special(player, enemies, room_rect)

    def _apply_special(self, player, enemies, room_rect) -> str:
        return ""

    # ----------------------------------------------------------
    # Estado del especial para el HUD
    # ----------------------------------------------------------
    @property
    def special_ready(self) -> bool:
        return self._special_timer == 0

    @property
    def special_ratio(self) -> float:
        """0.0 = en cooldown, 1.0 = listo"""
        return 1.0 if self._special_timer == 0 else \
               1.0 - (self._special_timer / self.SPECIAL_COOLDOWN)

    # ----------------------------------------------------------
    # HUD del especial (esquina inferior central)
    # ----------------------------------------------------------
    def draw_special_hud(self, surface: pygame.Surface,
                         font: pygame.font.Font) -> None:
        cx   = surface.get_width() // 2
        sh   = surface.get_height()
        bar_w, bar_h = 160, 10
        x    = cx - bar_w // 2
        y    = sh - 20

        # Fondo
        pygame.draw.rect(surface, (30, 25, 40), (x, y, bar_w, bar_h), border_radius=4)
        # Barra de cooldown
        fill_color = (180, 80, 220) if self.special_ready else (90, 40, 120)
        pygame.draw.rect(surface, fill_color,
                         (x, y, int(bar_w * self.special_ratio), bar_h),
                         border_radius=4)
        # Texto
        label_txt = f"[Q] {self.SPECIAL_NAME}" + \
                    (" — LISTO" if self.special_ready else
                     f" — {self._special_timer // 1000 + 1}s")
        label = font.render(label_txt, True, (200, 170, 230))
        surface.blit(label, (cx - label.get_width() // 2, y - 14))


# ============================================================
#  Guerrero — tanque melee
# ============================================================

class Warrior(CharacterClass):
    ID          = "warrior"
    NAME        = "Guerrero"
    COLOR       = (180, 80, 60)
    DESCRIPTION = "Alta defensa y daño en melee. Especial: golpe de área."

    HP_MOD       = 60
    ATTACK_MOD   = 10
    SPEED_MOD    = -0.3
    COOLDOWN_MOD = -100

    SPECIAL_NAME     = "Golpe Sísmico"
    SPECIAL_COOLDOWN = 6000

    def _apply_special(self, player, enemies, room_rect) -> str:
        """Daño en área alrededor del jugador."""
        radius  = 100
        damaged = 0
        dmg     = int(player.total_attack * 1.8)
        for enemy in enemies:
            if not enemy.is_alive():
                continue
            if player.distance_to(enemy) <= radius:
                enemy.take_damage(dmg)
                damaged += 1
        return f"Golpe Sísmico: -{dmg} a {damaged} enemigos" if damaged else "Golpe Sísmico: ningún objetivo"


# ============================================================
#  Arquero — daño a distancia
# ============================================================

class Archer(CharacterClass):
    ID          = "archer"
    NAME        = "Arquero"
    COLOR       = (80, 160, 80)
    DESCRIPTION = "Velocidad de ataque alta. Especial: lluvia de flechas."

    HP_MOD       = -10
    ATTACK_MOD   = 5
    SPEED_MOD    = 0.6
    COOLDOWN_MOD = -180   # ataca mucho más rápido

    SPECIAL_NAME     = "Lluvia de Flechas"
    SPECIAL_COOLDOWN = 7000

    def _apply_special(self, player, enemies, room_rect) -> str:
        """Ataca a TODOS los enemigos visibles a la vez."""
        dmg     = int(player.total_attack * 0.7)
        hit     = 0
        for enemy in enemies:
            if enemy.is_alive():
                enemy.take_damage(dmg)
                hit += 1
        return f"Lluvia de Flechas: -{dmg} a {hit} enemigos" if hit else "Lluvia de Flechas: sin objetivo"


# ============================================================
#  Monje — velocidad y esquiva
# ============================================================

class Monk(CharacterClass):
    ID          = "monk"
    NAME        = "Monje"
    COLOR       = (220, 180, 60)
    DESCRIPTION = "El más rápido. Especial: teletransporte hacia el enemigo más cercano."

    HP_MOD       = -20
    ATTACK_MOD   = 0
    SPEED_MOD    = 1.2
    COOLDOWN_MOD = -80

    SPECIAL_NAME     = "Paso del Viento"
    SPECIAL_COOLDOWN = 4000

    def _apply_special(self, player, enemies, room_rect) -> str:
        """Teleporta al jugador junto al enemigo más cercano y lo golpea."""
        alive = [e for e in enemies if e.is_alive()]
        if not alive:
            return "Paso del Viento: sin objetivo"

        target = min(alive, key=lambda e: player.distance_to(e))

        # Teleporta al jugador al lado del enemigo
        offset = 36
        new_x  = target.rect.centerx - player.rect.width  // 2 + offset
        new_y  = target.rect.centery - player.rect.height // 2
        player.rect.x = new_x
        player.rect.y = new_y
        player.rect.clamp_ip(room_rect)

        # Golpe garantizado
        dmg = int(player.total_attack * 1.4)
        target.take_damage(dmg)
        return f"Paso del Viento: -{dmg} a {target.name}"


# ============================================================
#  Hechicero — daño mágico en área
# ============================================================

class Sorcerer(CharacterClass):
    ID          = "sorcerer"
    NAME        = "Hechicero"
    COLOR       = (100, 80, 220)
    DESCRIPTION = "Bajo HP, daño mágico elevado. Especial: nova de energía."

    HP_MOD       = -30
    ATTACK_MOD   = 20
    SPEED_MOD    = 0.0
    COOLDOWN_MOD = 150   # cooldown más alto (compensa el daño extra)

    SPECIAL_NAME     = "Nova Arcana"
    SPECIAL_COOLDOWN = 8000

    def _apply_special(self, player, enemies, room_rect) -> str:
        """Pulso de energía que daña y empuja a todos los enemigos."""
        radius   = 160
        base_dmg = int(player.total_attack * 2.2)
        hit      = 0
        for enemy in enemies:
            if not enemy.is_alive():
                continue
            dist = player.distance_to(enemy)
            if dist > radius:
                continue

            # Daño cae con la distancia
            dmg = int(base_dmg * (1 - dist / radius * 0.4))
            enemy.take_damage(dmg)

            # Empuje radial
            dx = enemy.cx - player.cx
            dy = enemy.cy - player.cy
            length = max(1, (dx**2 + dy**2) ** 0.5)
            push   = 60
            enemy.rect.x += int(dx / length * push)
            enemy.rect.y += int(dy / length * push)
            enemy.rect.clamp_ip(room_rect)
            hit += 1

        return f"Nova Arcana: ≈-{base_dmg} a {hit} enemigos" if hit else "Nova Arcana: sin objetivo"


# ============================================================
#  Registro de clases — acceso por ID
# ============================================================

ALL_CLASSES: dict[str, type[CharacterClass]] = {
    Warrior.ID:  Warrior,
    Archer.ID:   Archer,
    Monk.ID:     Monk,
    Sorcerer.ID: Sorcerer,
}

def get_class(class_id: str) -> CharacterClass:
    cls = ALL_CLASSES.get(class_id, Warrior)
    return cls()
