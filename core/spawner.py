# ============================================================
#  core/spawner.py  —  Generador de enemigos desde JSON
#  Crea instancias de Enemy usando los datos del DataLoader
# ============================================================

import random
from entities.enemy import Enemy
from entities.boss import Boss
from entities.data_loader import DataLoader


class Spawner:
    """
    Genera grupos de enemigos para una sala dado un mundo y nivel.
    El nivel escala ligeramente los stats para que los runs largos
    sigan siendo un reto sin cambiar el diseño base del JSON.
    """

    BOSS_ROOM = 5

    def __init__(self):
        self._loader = DataLoader.get()

    # ----------------------------------------------------------
    # Genera N enemigos para una sala
    # ----------------------------------------------------------
    def spawn_room(self, world: str, room_level: int,
                   count: int, positions: list[tuple]) -> list[Enemy]:
        """
        world       : "japon" | "china"
        room_level  : número de sala (escala dificultad suavemente)
        count       : cuántos enemigos generar
        positions   : lista de (x, y) donde colocarlos
        """
        if room_level == self.BOSS_ROOM:
            boss_pos = positions[0] if positions else (0, 0)
            boss = self.spawn_boss(world, boss_pos, room_level)
            return [boss] if boss else []

        pool = self._loader.enemies_by_world(world)
        if not pool:
            return []

        enemies = []
        for i in range(min(count, len(positions))):
            data = random.choice(pool)
            sx, sy = positions[i]

            # Escala suave: +5% stats por cada sala superada
            scale  = 1.0 + (room_level - 1) * 0.05

            e = Enemy(
                x        = sx,
                y        = sy,
                enemy_id = data.id,
                hp       = int(data.hp     * scale),
                attack   = int(data.attack * scale),
                speed    = round(data.speed * min(scale, 1.5), 2),  # cap velocidad
                color    = data.color,
                name     = data.name,
            )
            e.aggro_dist = data.aggro_dist
            e.xp = int(data.xp * scale)
            enemies.append(e)

        return enemies

    # ----------------------------------------------------------
    # Genera un jefe
    # ----------------------------------------------------------
    def spawn_boss(self, world: str, position: tuple,
                   room_level: int = 1) -> Enemy | None:
        bosses = [
            b for b in self._loader._bosses.values()
            if b.world == world
        ]
        if not bosses:
            return None

        data   = random.choice(bosses)
        scale  = 1.0 + (room_level - 1) * 0.08   # jefes escalan más fuerte
        sx, sy = position

        boss = Boss(
            x        = sx,
            y        = sy,
            enemy_id = data.id,
            hp       = int(data.hp     * scale),
            attack   = int(data.attack * scale),
            speed    = data.speed,
            color    = data.color,
            name     = data.name,
            total_phases = data.phases,
        )
        # Los jefes también definen su radio de persecución en los datos.
        # Sin esto usaban el valor por defecto de Enemy (200 px).
        boss.aggro_dist = data.aggro_dist
        boss.xp = int(data.xp * scale)
        return boss
