# ============================================================
#  core/progression.py  —  XP, niveles y puntos de habilidad
#  Maneja la progresión dentro de un run
# ============================================================

import math


# XP necesaria para subir al nivel N  (curva suave)
def xp_for_level(level: int) -> int:
    return int(30 * (level ** 1.6))


class LevelSystem:
    """
    Gestiona XP y niveles del jugador dentro de un run.
    Cada nivel otorga un punto de habilidad para gastar.
    """

    MAX_LEVEL = 30

    def __init__(self):
        self.level:   int = 1
        self.xp:      int = 0
        self.xp_next: int = xp_for_level(2)
        self.skill_points: int = 0
        self._level_ups: list[int] = []   # niveles recién alcanzados (para animar)

    # ----------------------------------------------------------
    # Añadir XP
    # ----------------------------------------------------------
    def add_xp(self, amount: int) -> bool:
        """
        Suma XP. Devuelve True si hubo level up.
        """
        if self.level >= self.MAX_LEVEL:
            return False

        self.xp += amount
        leveled = False

        while self.xp >= self.xp_next and self.level < self.MAX_LEVEL:
            self.xp      -= self.xp_next
            self.level   += 1
            self.xp_next  = xp_for_level(self.level + 1)
            self.skill_points += 1
            self._level_ups.append(self.level)
            leveled = True

        return leveled

    # ----------------------------------------------------------
    # Gastar punto de habilidad
    # ----------------------------------------------------------
    def spend_point(self) -> bool:
        if self.skill_points <= 0:
            return False
        self.skill_points -= 1
        return True

    # ----------------------------------------------------------
    # Progreso hacia el siguiente nivel (0.0 → 1.0)
    # ----------------------------------------------------------
    @property
    def xp_ratio(self) -> float:
        if self.level >= self.MAX_LEVEL:
            return 1.0
        return min(1.0, self.xp / self.xp_next)

    # ----------------------------------------------------------
    # Consume los level-ups pendientes (para animar en HUD)
    # ----------------------------------------------------------
    def pop_level_ups(self) -> list[int]:
        ups = list(self._level_ups)
        self._level_ups.clear()
        return ups

    # ----------------------------------------------------------
    # Resumen para guardar partida
    # ----------------------------------------------------------
    def to_dict(self) -> dict:
        return {
            "level":        self.level,
            "xp":           self.xp,
            "skill_points": self.skill_points,
        }
