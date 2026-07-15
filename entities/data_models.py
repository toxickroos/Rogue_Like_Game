# ============================================================
#  entities/data_models.py  —  Estructuras de datos del juego
#  Dataclasses que representan enemigos, items y equipamiento
#  Se instancian desde el data_loader al leer los JSON
# ============================================================

from dataclasses import dataclass, field
from typing import Optional


# ----------------------------------------------------------
# RAREZA — define la probabilidad de drop y el color en HUD
# ----------------------------------------------------------
RARITY_COLORS = {
    "comun":      (180, 180, 180),   # gris
    "inusual":    ( 80, 200,  80),   # verde
    "raro":       ( 80, 120, 220),   # azul
    "epico":      (160,  60, 220),   # morado
    "legendario": (220, 160,  30),   # dorado
}

RARITY_DROP_CHANCE = {
    "comun":      0.40,
    "inusual":    0.25,
    "raro":       0.15,
    "epico":      0.05,
    "legendario": 0.01,
}


# ----------------------------------------------------------
# ITEM / EQUIPAMIENTO
# ----------------------------------------------------------
@dataclass
class ItemStats:
    """Modificadores de estadísticas que da un ítem al equiparse."""
    hp_bonus:      int = 0
    attack_bonus:  int = 0
    speed_bonus:   float = 0.0
    defense:       int = 0     # reduce el daño recibido


@dataclass
class Item:
    id:          str            # identificador único  ej: "katana_comun"
    name:        str            # nombre visible       ej: "Katana común"
    slot:        str            # "arma" | "cabeza" | "armadura" | "zapatos"
    set_id:      str            # a qué conjunto pertenece  ej: "set_samurai"
    rarity:      str            # "comun" | "inusual" | "raro" | "epico" | "legendario"
    stats:       ItemStats      # bonificaciones al equiparse
    description: str = ""

    @property
    def drop_chance(self) -> float:
        return RARITY_DROP_CHANCE.get(self.rarity, 0.0)

    @property
    def color(self) -> tuple:
        return RARITY_COLORS.get(self.rarity, (200, 200, 200))


# ----------------------------------------------------------
# CONJUNTO (SET) DE EQUIPAMIENTO
# ----------------------------------------------------------
@dataclass
class SetBonus:
    """Bono que se activa al completar 5 piezas del mismo conjunto."""
    set_id:      str
    name:        str
    description: str
    bonus:       ItemStats      # stats extra al completar el set


# ----------------------------------------------------------
# ENEMIGO
# ----------------------------------------------------------
@dataclass
class EnemyData:
    """Plantilla de datos para un tipo de enemigo (leída del JSON)."""
    id:          str
    name:        str
    hp:          int
    attack:      int
    speed:       float
    aggro_dist:  int
    color:       tuple          # (R, G, B)
    loot_table:  list[str]      # lista de item IDs que puede dropear
    world:       str = "todos"  # mundo al que pertenece o "todos"
    description: str = ""


# ----------------------------------------------------------
# INVENTARIO DEL JUGADOR
# ----------------------------------------------------------
@dataclass
class Inventory:
    """
    Slots de equipamiento activo del jugador.
    Cada slot acepta un Item o None.
    """
    arma:     Optional[Item] = None
    cabeza:   Optional[Item] = None
    armadura: Optional[Item] = None
    zapatos:  Optional[Item] = None

    # Items sueltos recogidos (aún no equipados)
    bag: list = field(default_factory=list)

    def equip(self, item: Item) -> Optional[Item]:
        """
        Equipa un ítem en su slot correspondiente.
        Devuelve el ítem que estaba antes (o None si estaba vacío).
        """
        previous = getattr(self, item.slot, None)
        setattr(self, item.slot, item)
        return previous

    def equipped_items(self) -> list[Item]:
        """Lista de ítems actualmente equipados (sin Nones)."""
        return [i for i in (self.arma, self.cabeza, self.armadura, self.zapatos)
                if i is not None]

    def active_set_ids(self) -> dict[str, int]:
        """
        Cuenta cuántas piezas de cada conjunto están equipadas.
        Devuelve {set_id: cantidad}.
        """
        counts: dict[str, int] = {}
        for item in self.equipped_items():
            counts[item.set_id] = counts.get(item.set_id, 0) + 1
        return counts

    def total_stats(self) -> ItemStats:
        """Suma de todos los stats de los ítems equipados."""
        total = ItemStats()
        for item in self.equipped_items():
            total.hp_bonus     += item.stats.hp_bonus
            total.attack_bonus += item.stats.attack_bonus
            total.speed_bonus  += item.stats.speed_bonus
            total.defense      += item.stats.defense
        return total
