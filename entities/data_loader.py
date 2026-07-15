# ============================================================
#  entities/data_loader.py  —  Carga de datos desde JSON
#  Convierte dicts crudos en dataclasses tipadas y limpias
# ============================================================

import json
import random
from dataclasses import dataclass, field
from pathlib import Path

# Ruta base hacia la carpeta data/
DATA_DIR = Path(__file__).parent.parent / "data"


# ============================================================
#  Dataclasses — estructuras de datos tipadas
# ============================================================

@dataclass
class EnemyData:
    id:          str
    name:        str
    world:       str
    hp:          int
    attack:      int
    speed:       float
    aggro_dist:  float
    color:       tuple
    drop_table:  list[str]
    drop_chance: float
    xp:          int
    phases:      int = 1          # solo jefes usan esto


@dataclass
class ItemStats:
    attack: int   = 0
    speed:  float = 0.0
    hp:     int   = 0


@dataclass
class ItemData:
    id:      str
    name:    str
    slot:    str          # arma | cabeza | armadura | calzado | accesorio
    rarity:  str          # comun | inusual | raro | epico | legendario
    world:   str
    set:     str | None
    stats:   ItemStats
    color:   tuple = field(default_factory=lambda: (180, 180, 180))


@dataclass
class SetData:
    id:     str
    name:   str
    pieces: list[str]
    bonus:  ItemStats


# ============================================================
#  Loader principal
# ============================================================

class DataLoader:
    """
    Carga y cachea los datos de enemigos e ítems.
    Úsalo como singleton: DataLoader.get()
    """

    _instance = None

    def __init__(self):
        self._enemies: dict[str, EnemyData] = {}
        self._bosses:  dict[str, EnemyData] = {}
        self._items:   dict[str, ItemData]  = {}
        self._sets:    dict[str, SetData]   = {}
        self._rarities: dict[str, dict]     = {}
        self._load_all()

    @classmethod
    def get(cls) -> "DataLoader":
        """Singleton — llama DataLoader.get() desde cualquier módulo."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    # ----------------------------------------------------------
    # Carga desde JSON
    # ----------------------------------------------------------
    def _load_all(self) -> None:
        self._load_enemies()
        self._load_items()

    def _load_enemies(self) -> None:
        path = DATA_DIR / "enemies.json"
        with open(path, encoding="utf-8") as f:
            raw = json.load(f)

        for e in raw["enemies"]:
            data = self._parse_enemy(e)
            self._enemies[data.id] = data

        for b in raw["bosses"]:
            data = self._parse_enemy(b)
            self._bosses[data.id] = data

    def _parse_enemy(self, e: dict) -> EnemyData:
        return EnemyData(
            id          = e["id"],
            name        = e["name"],
            world       = e["world"],
            hp          = e["hp"],
            attack      = e["attack"],
            speed       = e["speed"],
            aggro_dist  = e["aggro_dist"],
            color       = tuple(e["color"]),
            drop_table  = e["drop_table"],
            drop_chance = e["drop_chance"],
            xp          = e["xp"],
            phases      = e.get("phases", 1),
        )

    def _load_items(self) -> None:
        path = DATA_DIR / "items.json"
        with open(path, encoding="utf-8") as f:
            raw = json.load(f)

        self._rarities = raw["rarities"]

        for s_id, s in raw["sets"].items():
            bonus = ItemStats(
                attack = s["bonus"].get("attack", 0),
                speed  = s["bonus"].get("speed",  0.0),
                hp     = s["bonus"].get("hp",     0),
            )
            self._sets[s_id] = SetData(
                id     = s_id,
                name   = s["name"],
                pieces = s["pieces"],
                bonus  = bonus,
            )

        for it in raw["items"]:
            rarity_color = tuple(self._rarities[it["rarity"]]["color"])
            stats = ItemStats(
                attack = it["stats"].get("attack", 0),
                speed  = it["stats"].get("speed",  0.0),
                hp     = it["stats"].get("hp",     0),
            )
            item = ItemData(
                id     = it["id"],
                name   = it["name"],
                slot   = it["slot"],
                rarity = it["rarity"],
                world  = it["world"],
                set    = it.get("set"),
                stats  = stats,
                color  = rarity_color,
            )
            self._items[item.id] = item

    # ----------------------------------------------------------
    # Acceso a datos
    # ----------------------------------------------------------
    def get_enemy(self, enemy_id: str) -> EnemyData | None:
        return self._enemies.get(enemy_id) or self._bosses.get(enemy_id)

    def get_boss(self, boss_id: str) -> EnemyData | None:
        return self._bosses.get(boss_id)

    def enemies_by_world(self, world: str) -> list[EnemyData]:
        return [e for e in self._enemies.values() if e.world == world]

    def get_item(self, item_id: str) -> ItemData | None:
        return self._items.get(item_id)

    def get_set(self, set_id: str) -> SetData | None:
        return self._sets.get(set_id)

    # ----------------------------------------------------------
    # Sistema de drops
    # ----------------------------------------------------------
    def roll_drop(self, enemy: EnemyData) -> ItemData | None:
        """
        Decide si el enemigo suelta algo y cuál ítem.
        Usa drop_chance base del enemigo y drop_weight de la rareza
        para favorecer ítems comunes sobre legendarios.
        """
        if random.random() > enemy.drop_chance:
            return None   # no soltó nada

        # Filtra ítems disponibles en el drop_table del enemigo
        candidates = [
            self._items[iid]
            for iid in enemy.drop_table
            if iid in self._items
        ]
        if not candidates:
            return None

        # Peso por rareza (más común = más probable)
        weights = [
            self._rarities[it.rarity]["drop_weight"]
            for it in candidates
        ]
        return random.choices(candidates, weights=weights, k=1)[0]

    # ----------------------------------------------------------
    # Verificación de set completo
    # ----------------------------------------------------------
    def check_set_bonus(self, equipped_ids: list[str]) -> list[SetData]:
        """
        Recibe la lista de IDs de ítems equipados.
        Devuelve los sets completos que el jugador tiene activos.
        """
        active_sets = []
        for set_data in self._sets.values():
            if all(pid in equipped_ids for pid in set_data.pieces):
                active_sets.append(set_data)
        return active_sets
