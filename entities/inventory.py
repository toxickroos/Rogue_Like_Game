# ============================================================
#  entities/inventory.py  —  Inventario y equipamiento
#  Acepta bonos meta para ampliar la bolsa
# ============================================================

from entities.data_loader import DataLoader, ItemData, ItemStats, SetData

SLOTS = ["arma", "cabeza", "armadura", "calzado", "accesorio"]


class Inventory:

    BASE_BAG_SIZE = 16

    def __init__(self, meta=None):
        self.equipped: dict[str, ItemData | None] = {slot: None for slot in SLOTS}
        extra = meta.get_extra_bag_slots() if meta else 0
        self.bag_size = self.BASE_BAG_SIZE + extra
        self.bag: list[ItemData] = []
        self._loader = DataLoader.get()

    def pick_up(self, item: ItemData) -> bool:
        if len(self.bag) >= self.bag_size:
            return False
        self.bag.append(item)
        return True

    def equip(self, item: ItemData) -> ItemData | None:
        if item not in self.bag:
            return None
        slot     = item.slot
        previous = self.equipped[slot]
        if previous is not None:
            self.bag.append(previous)
        self.equipped[slot] = item
        self.bag.remove(item)
        return previous

    def unequip(self, slot: str) -> bool:
        item = self.equipped.get(slot)
        if item is None or len(self.bag) >= self.bag_size:
            return False
        self.bag.append(item)
        self.equipped[slot] = None
        return True

    def total_stats(self) -> ItemStats:
        total = ItemStats()
        for item in self.equipped.values():
            if item is None:
                continue
            total.attack += item.stats.attack
            total.speed  += item.stats.speed
            total.hp     += item.stats.hp
        for set_data in self.active_sets():
            total.attack += set_data.bonus.attack
            total.speed  += set_data.bonus.speed
            total.hp     += set_data.bonus.hp
        return total

    def active_sets(self) -> list[SetData]:
        equipped_ids = [item.id for item in self.equipped.values() if item]
        return self._loader.check_set_bonus(equipped_ids)

    def set_progress(self) -> list[dict]:
        equipped_ids = {item.id for item in self.equipped.values() if item}
        progress = []
        for set_data in self._loader._sets.values():
            owned = sum(1 for pid in set_data.pieces if pid in equipped_ids)
            if owned > 0:
                progress.append({
                    "name":     set_data.name,
                    "owned":    owned,
                    "total":    len(set_data.pieces),
                    "complete": owned == len(set_data.pieces),
                })
        return progress

    def equipped_ids(self) -> dict[str, str | None]:
        return {slot: (item.id if item else None) for slot, item in self.equipped.items()}
