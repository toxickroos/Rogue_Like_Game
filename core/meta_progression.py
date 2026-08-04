# ============================================================
#  core/meta_progression.py  —  Progresión entre runs
#  Oro persistente + árbol de mejoras permanentes
# ============================================================

import json
from pathlib import Path

SAVE_PATH = Path("save_meta.json")


# ============================================================
#  Árbol de mejoras permanentes
#  Cada mejora tiene: costo en oro, nivel máximo y efecto
# ============================================================

META_UPGRADES = {
    "hp_base": {
        "name":    "Vitalidad",
        "desc":    "+10 HP máximo permanente por nivel",
        "max_lvl": 10,
        "cost":    lambda lvl: 20 + lvl * 15,   # costo crece con el nivel
        "effect":  lambda lvl: lvl * 10,         # HP extra total
    },
    "attack_base": {
        "name":    "Fuerza Interior",
        "desc":    "+3 ATK permanente por nivel",
        "max_lvl": 10,
        "cost":    lambda lvl: 25 + lvl * 20,
        "effect":  lambda lvl: lvl * 3,
    },
    "speed_base": {
        "name":    "Paso Ligero",
        "desc":    "+0.2 velocidad permanente por nivel",
        "max_lvl": 5,
        "cost":    lambda lvl: 30 + lvl * 25,
        "effect":  lambda lvl: round(lvl * 0.2, 1),
    },
    "drop_bonus": {
        "name":    "Fortuna del Guerrero",
        "desc":    "+5% probabilidad de drop por nivel",
        "max_lvl": 8,
        "cost":    lambda lvl: 40 + lvl * 30,
        "effect":  lambda lvl: lvl * 0.05,
    },
    "xp_bonus": {
        "name":    "Mente Afilada",
        "desc":    "+10% XP ganada por nivel",
        "max_lvl": 5,
        "cost":    lambda lvl: 35 + lvl * 20,
        "effect":  lambda lvl: round(1.0 + lvl * 0.10, 2),   # multiplicador
    },
    "bag_size": {
        "name":    "Bolsa del Viajero",
        "desc":    "+4 espacios en la bolsa por nivel",
        "max_lvl": 4,
        "cost":    lambda lvl: 50 + lvl * 40,
        "effect":  lambda lvl: lvl * 4,
    },
}


# ============================================================
#  Clase principal
# ============================================================

class MetaProgression:
    """
    Gestiona el oro acumulado y las mejoras permanentes.
    Se guarda en disco entre runs.
    """

    def __init__(self):
        self.gold:    int = 0
        self.levels:  dict[str, int] = {uid: 0 for uid in META_UPGRADES}
        self.total_runs:  int = 0
        self.total_kills: int = 0
        self.total_time:  int = 0   # segundos jugados en total
        self.load()

    # ----------------------------------------------------------
    # Oro
    # ----------------------------------------------------------
    def add_gold(self, amount: int) -> None:
        self.gold += amount

    def can_afford(self, upgrade_id: str) -> bool:
        lvl  = self.levels.get(upgrade_id, 0)
        data = META_UPGRADES.get(upgrade_id)
        if data is None or lvl >= data["max_lvl"]:
            return False
        return self.gold >= data["cost"](lvl)

    def buy(self, upgrade_id: str) -> bool:
        if not self.can_afford(upgrade_id):
            return False
        lvl        = self.levels[upgrade_id]
        cost       = META_UPGRADES[upgrade_id]["cost"](lvl)
        self.gold -= cost
        self.levels[upgrade_id] += 1
        self.save()
        return True

    # ----------------------------------------------------------
    # Efectos activos (para aplicar al jugador al inicio del run)
    # ----------------------------------------------------------
    def get_bonus_hp(self) -> int:
        return int(META_UPGRADES["hp_base"]["effect"](self.levels["hp_base"]))

    def get_bonus_attack(self) -> int:
        return int(META_UPGRADES["attack_base"]["effect"](self.levels["attack_base"]))

    def get_bonus_speed(self) -> float:
        return META_UPGRADES["speed_base"]["effect"](self.levels["speed_base"])

    def get_drop_bonus(self) -> float:
        return META_UPGRADES["drop_bonus"]["effect"](self.levels["drop_bonus"])

    def get_xp_multiplier(self) -> float:
        return META_UPGRADES["xp_bonus"]["effect"](self.levels["xp_bonus"])

    def get_extra_bag_slots(self) -> int:
        return int(META_UPGRADES["bag_size"]["effect"](self.levels["bag_size"]))

    # ----------------------------------------------------------
    # Fin de run — registra stats y recompensa oro
    # ----------------------------------------------------------
    def end_run(self, kills: int, level_reached: int,
                time_seconds: int, cleared: bool) -> int:
        """
        Calcula el oro ganado al terminar un run.
        Devuelve la cantidad de oro ganada.
        """
        self.total_runs  += 1
        self.total_kills += kills
        self.total_time  += time_seconds

        # Fórmula de recompensa
        gold_earned  = kills * 3
        gold_earned += level_reached * 5
        gold_earned += time_seconds // 60 * 2        # 2 oro por minuto jugado
        if cleared:
            gold_earned += 30                        # bonus por despejar sala

        # Bonus de tiempo acumulado (compensa horas invertidas)
        hours_total   = self.total_time // 3600
        gold_earned  += hours_total * 5              # 5 oro extra por cada hora total jugada

        self.add_gold(gold_earned)
        self.save()
        return gold_earned

    # ----------------------------------------------------------
    # Resumen de mejoras activas
    # ----------------------------------------------------------
    def summary(self) -> list[dict]:
        result = []
        for uid, data in META_UPGRADES.items():
            lvl = self.levels[uid]
            result.append({
                "id":      uid,
                "name":    data["name"],
                "desc":    data["desc"],
                "level":   lvl,
                "max_lvl": data["max_lvl"],
                "cost":    data["cost"](lvl) if lvl < data["max_lvl"] else None,
                "effect":  data["effect"](lvl),
            })
        return result

    # ----------------------------------------------------------
    # Guardado / carga en disco
    # ----------------------------------------------------------
    def save(self) -> None:
        data = {
            "gold":         self.gold,
            "levels":       self.levels,
            "total_runs":   self.total_runs,
            "total_kills":  self.total_kills,
            "total_time":   self.total_time,
        }
        with open(SAVE_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def load(self) -> None:
        if not SAVE_PATH.exists():
            return
        try:
            with open(SAVE_PATH, encoding="utf-8") as f:
                data = json.load(f)
            self.gold        = data.get("gold", 0)
            self.total_runs  = data.get("total_runs", 0)
            self.total_kills = data.get("total_kills", 0)
            self.total_time  = data.get("total_time", 0)
            for uid in META_UPGRADES:
                self.levels[uid] = data.get("levels", {}).get(uid, 0)
        except (json.JSONDecodeError, KeyError):
            pass   # archivo corrupto — empieza de cero

    def reset(self) -> None:
        """Borra todo el progreso meta (para debug / nuevo juego)."""
        if SAVE_PATH.exists():
            SAVE_PATH.unlink()
        self.gold = 0
        self.levels = {uid: 0 for uid in META_UPGRADES}
        self.total_runs = 0
        self.total_kills = 0
        self.total_time = 0
