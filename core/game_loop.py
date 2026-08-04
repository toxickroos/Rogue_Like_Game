# ============================================================
#  core/game_loop.py  —  Loop principal con jefes y proyectiles
# ============================================================

import pygame
from core.room             import Room
from core.spawner          import Spawner
from core.meta_progression import MetaProgression
from core.error_handler    import log_error
from entities.player       import Player
from entities.boss         import Boss
from entities.combat       import CombatSystem
from settings import FPS, COLOR_BG, COLOR_TEXT, SCREEN_W, SCREEN_H


class GameLoop:

    ENEMIES_PER_ROOM = 4

    def __init__(self, screen, clock, meta, world="japon", class_id="warrior"):
        self.screen   = screen
        self.clock    = clock
        self.font_sm  = pygame.font.SysFont("monospace", 13)
        self.font_md  = pygame.font.SysFont("monospace", 22, bold=True)
        self.meta     = meta
        self.world    = world
        self.class_id = class_id
        self.spawner  = Spawner()
        self.room_number = 1
        self._boss    = None
        self._setup()

    def _setup(self):
        try:
            self.room   = Room(world=self.world)
            cx = self.room.room_rect.centerx
            cy = self.room.room_rect.centery
            self.player = Player(cx, cy, meta=self.meta, class_id=self.class_id)

            spawns  = self._enemy_spawn_positions()
            enemies = self.spawner.spawn_room(
                world=self.world, room_level=self.room_number,
                count=self.ENEMIES_PER_ROOM, positions=spawns)

            # Detecta si hay jefe
            self._boss = next((e for e in enemies if isinstance(e, Boss)), None)

            self.combat   = CombatSystem(self.player, enemies, meta=self.meta)
            self.state    = "playing"
            self.running  = True
            self.run_time = 0
            self._end_gold = 0
        except Exception as e:
            log_error(e, "GameLoop._setup")
            raise

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS)
            self._handle_events()
            self._update(dt)
            self._draw()

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                if event.key == pygame.K_SPACE and self.state == "playing":
                    self.combat.player_attack()
                if event.key == pygame.K_q and self.state == "playing":
                    self.combat.player_special(self.room.room_rect)
                if event.key == pygame.K_e and self.state == "playing":
                    bag = self.player.inventory.bag
                    if bag:
                        self.player.inventory.equip(bag[0])
                if event.key == pygame.K_r and self.state in ("dead", "cleared"):
                    self.room_number = 1
                    self._setup()
                if event.key == pygame.K_n and self.state == "cleared":
                    self.room_number += 1
                    self._next_room()
                if event.key == pygame.K_m and self.state in ("dead", "cleared"):
                    self.state = "shop"
                if self.state == "shop":
                    idx = event.key - pygame.K_1
                    upgrades = list(self.meta.summary())
                    if 0 <= idx < len(upgrades):
                        self.meta.buy(upgrades[idx]["id"])
                if event.key == pygame.K_BACKSPACE and self.state == "shop":
                    self.room_number = 1
                    self._setup()

    def _enemy_spawn_positions(self):
        if self.room_number == self.spawner.BOSS_ROOM:
            return [self.room.room_rect.center]
        return self.room.spawn_positions(self.ENEMIES_PER_ROOM)

    def _next_room(self):
        try:
            self.room  = Room(world=self.world)
            spawns     = self._enemy_spawn_positions()
            enemies    = self.spawner.spawn_room(
                world=self.world, room_level=self.room_number,
                count=self.ENEMIES_PER_ROOM, positions=spawns)
            self._boss = next((e for e in enemies if isinstance(e, Boss)), None)
            # El jefe aparece en el centro. El jugador entra por el borde
            # inferior para evitar que ambos nazcan superpuestos y reciba un
            # golpe inevitable en el primer frame.
            if self.room_number == self.spawner.BOSS_ROOM:
                self.player.rect.center = (
                    self.room.room_rect.centerx,
                    self.room.room_rect.bottom - self.player.rect.height // 2,
                )
            else:
                self.player.rect.center = self.room.room_rect.center
            self.combat = CombatSystem(self.player, enemies, meta=self.meta)
            self.state  = "playing"
        except Exception as e:
            log_error(e, "_next_room")
            raise

    def _update(self, dt):
        if self.state != "playing":
            return
        self.run_time += dt
        self.player.update(dt, self.room.room_rect)
        self.combat.update(dt, self.room.room_rect)
        if self.combat.player_is_dead():
            self._finish_run(cleared=False)
        elif self.combat.all_enemies_dead():
            self._finish_run(cleared=True)

    def _finish_run(self, cleared):
        seconds = self.run_time // 1000
        self._end_gold = self.meta.end_run(
            kills=self.combat.kills,
            level_reached=self.player.leveling.level,
            time_seconds=seconds,
            cleared=cleared)
        self.state = "cleared" if cleared else "dead"

    def _draw(self):
        self.screen.fill(COLOR_BG)
        if self.state == "shop":
            self._draw_shop()
            pygame.display.flip()
            return

        self.room.draw(self.screen)
        self.combat.particles.draw(self.screen)

        for drop in self.combat.drops:
            drop.draw(self.screen, self.font_sm)
        for enemy in self.combat.get_enemies():
            enemy.draw(self.screen)

        self.player.draw(self.screen)
        self.player.draw_hud(self.screen, self.font_sm)
        self._draw_combat_log()
        self._draw_bag()
        self._draw_run_info()

        # HUD del jefe (si está vivo)
        if self._boss and self._boss.is_alive():
            self._boss.draw_boss_hud(self.screen, self.font_sm)

        if self.state in ("dead", "cleared"):
            self._draw_end_screen()

        pygame.display.flip()

    def _draw_combat_log(self):
        for i, entry in enumerate(self.combat.log.entries()):
            lbl = self.font_sm.render(entry, True, (180, 160, 120))
            self.screen.blit(lbl, (10, 10 + i * 18))

    def _draw_bag(self):
        bag = self.player.inventory.bag
        if not bag:
            return
        x, y = SCREEN_W - 165, 10
        self.screen.blit(self.font_sm.render("Bolsa:", True, COLOR_TEXT), (x, y))
        for i, item in enumerate(bag[:8]):
            lbl = self.font_sm.render(f"  {item.name[:18]}", True, item.color)
            self.screen.blit(lbl, (x, y + 16 + i * 16))
        self.screen.blit(
            self.font_sm.render("[E] equipar", True, (100, 100, 80)),
            (x, y + 16 + min(len(bag), 8) * 16 + 4))

    def _draw_run_info(self):
        seconds = self.run_time // 1000
        mins, secs = divmod(seconds, 60)
        world_labels = {"japon": "Japón", "china": "China", "mongolia": "Mongolia"}
        world_label  = world_labels.get(self.world, self.world)
        sala_txt = f"SALA DEL JEFE" if self.room_number == self.spawner.BOSS_ROOM \
                   else f"Sala {self.room_number}"
        info = self.font_sm.render(
            f"{world_label}  {sala_txt}  |  "
            f"Kills: {self.combat.kills}  |  "
            f"Oro: {self.meta.gold}  |  {mins:02d}:{secs:02d}",
            True, COLOR_TEXT)
        self.screen.blit(info, (SCREEN_W // 2 - info.get_width() // 2, 6))

    def _draw_end_screen(self):
        overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        self.screen.blit(overlay, (0, 0))
        cx = SCREEN_W // 2
        boss_cleared = self._boss and not self._boss.is_alive()
        if self.state == "cleared" and boss_cleared:
            title_txt, title_col = "¡JEFE DERROTADO!", (255, 200, 40)
        elif self.state == "cleared":
            title_txt, title_col = "¡SALA DESPEJADA!", (80, 220, 120)
        else:
            title_txt, title_col = "¡HAS MUERTO!", (220, 80, 80)
        title = self.font_md.render(title_txt, True, title_col)
        self.screen.blit(title, (cx - title.get_width() // 2, SCREEN_H // 2 - 90))
        lines = [
            f"Clase             :  {self.player.char_class.NAME}",
            f"Sala alcanzada    :  {self.room_number}",
            f"Kills             :  {self.combat.kills}",
            f"Nivel alcanzado   :  {self.player.leveling.level}",
            f"Oro ganado        :  +{self._end_gold}  (total: {self.meta.gold})",
            f"Tiempo            :  "
            f"{self.run_time // 60000:02d}:{(self.run_time // 1000) % 60:02d}",
            "",
            "[R] Nuevo run     [N] Siguiente sala     [M] Tienda",
        ]
        for i, line in enumerate(lines):
            lbl = self.font_sm.render(line, True, COLOR_TEXT)
            self.screen.blit(lbl, (cx - lbl.get_width() // 2,
                                   SCREEN_H // 2 - 30 + i * 20))

    def _draw_shop(self):
        cx = SCREEN_W // 2
        title = self.font_md.render("Mejoras Permanentes", True, (220, 180, 60))
        self.screen.blit(title, (cx - title.get_width() // 2, 30))
        gold_lbl = self.font_sm.render(
            f"Oro disponible: {self.meta.gold}", True, (220, 200, 80))
        self.screen.blit(gold_lbl, (cx - gold_lbl.get_width() // 2, 68))
        for i, upg in enumerate(self.meta.summary()):
            y     = 100 + i * 52
            maxed = upg["level"] >= upg["max_lvl"]
            cost  = upg["cost"]
            can   = (not maxed) and self.meta.gold >= (cost or 0)
            pygame.draw.rect(self.screen, (30, 40, 30) if can else (30, 20, 20),
                             (cx - 280, y - 4, 560, 44), border_radius=6)
            name_lbl = self.font_sm.render(
                f"[{i+1}] {upg['name']}  Nv {upg['level']}/{upg['max_lvl']}",
                True, (220, 200, 80) if can else (120, 110, 80))
            self.screen.blit(name_lbl, (cx - 270, y))
            desc_lbl = self.font_sm.render(upg["desc"], True, (140, 130, 110))
            self.screen.blit(desc_lbl, (cx - 270, y + 18))
            if maxed:
                cost_lbl = self.font_sm.render("MÁXIMO", True, (80, 200, 120))
            else:
                cost_lbl = self.font_sm.render(
                    f"{cost} oro", True, (220, 200, 80) if can else (140, 80, 80))
            self.screen.blit(cost_lbl, (cx + 200, y + 10))
        hint = self.font_sm.render(
            "[1-6] Comprar     [BACKSPACE] Nuevo run", True, (100, 100, 80))
        self.screen.blit(hint, (cx - hint.get_width() // 2, SCREEN_H - 30))
