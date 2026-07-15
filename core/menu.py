# ============================================================
#  core/menu.py  —  Pantalla de inicio
#  Selección de mundo y clase de personaje
# ============================================================

import pygame
from entities.character_class import ALL_CLASSES
from settings import SCREEN_W, SCREEN_H, COLOR_BG, COLOR_TEXT, TITLE


class MainMenu:
    """
    Dos pantallas:
    1. Selección de clase
    2. Selección de mundo
    Devuelve (class_id, world) o (None, None) si se cierra.
    """

    WORLDS = [
        {"id": "japon", "label": "Japón Feudal",   "color": (200, 80,  80)},
        {"id": "china", "label": "China Imperial",  "color": (80,  180, 120)},
    ]

    def __init__(self, screen: pygame.Surface, clock: pygame.time.Clock, meta):
        self.screen   = screen
        self.clock    = clock
        self.meta     = meta
        self.font_lg  = pygame.font.SysFont("monospace", 28, bold=True)
        self.font_md  = pygame.font.SysFont("monospace", 18, bold=True)
        self.font_sm  = pygame.font.SysFont("monospace", 13)
        self._step    = "class"   # "class" → "world"
        self._class_id = None

    # ----------------------------------------------------------
    # Loop principal — devuelve (class_id, world) o (None, None)
    # ----------------------------------------------------------
    def run(self) -> tuple[str | None, str | None]:
        while True:
            self.clock.tick(60)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None, None
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if self._step == "world":
                            self._step = "class"   # vuelve atrás
                        else:
                            return None, None

                    # Selección de clase
                    if self._step == "class":
                        classes = list(ALL_CLASSES.values())
                        idx = event.key - pygame.K_1
                        if 0 <= idx < len(classes):
                            self._class_id = classes[idx].ID
                            self._step     = "world"

                    # Selección de mundo
                    elif self._step == "world":
                        idx = event.key - pygame.K_1
                        if 0 <= idx < len(self.WORLDS):
                            return self._class_id, self.WORLDS[idx]["id"]

            self._draw()

    # ----------------------------------------------------------
    # Dibujo
    # ----------------------------------------------------------
    def _draw(self) -> None:
        self.screen.fill(COLOR_BG)
        cx = SCREEN_W // 2

        # Título
        title = self.font_lg.render(TITLE, True, (220, 190, 100))
        self.screen.blit(title, (cx - title.get_width() // 2, 30))

        # Stats meta
        meta_lines = [
            f"Oro: {self.meta.gold}   "
            f"Runs: {self.meta.total_runs}   "
            f"Kills: {self.meta.total_kills}   "
            f"Tiempo: {self.meta.total_time // 3600}h {(self.meta.total_time % 3600) // 60}m"
        ]
        for i, line in enumerate(meta_lines):
            lbl = self.font_sm.render(line, True, (140, 120, 80))
            self.screen.blit(lbl, (cx - lbl.get_width() // 2, 72 + i * 18))

        pygame.draw.line(self.screen, (60, 50, 35),
                         (cx - 260, 100), (cx + 260, 100), 1)

        if self._step == "class":
            self._draw_class_select(cx)
        else:
            self._draw_world_select(cx)

        pygame.display.flip()

    def _draw_class_select(self, cx: int) -> None:
        title = self.font_md.render("Elige tu clase:", True, COLOR_TEXT)
        self.screen.blit(title, (cx - title.get_width() // 2, 116))

        classes = list(ALL_CLASSES.values())
        for i, cls in enumerate(classes):
            y   = 152 + i * 96
            box = pygame.Rect(cx - 260, y, 520, 80)
            pygame.draw.rect(self.screen, (22, 18, 14), box, border_radius=10)
            pygame.draw.rect(self.screen, cls.COLOR,   box, width=2, border_radius=10)

            # Nombre
            name_lbl = self.font_md.render(
                f"[{i+1}]  {cls.NAME}", True, cls.COLOR)
            self.screen.blit(name_lbl, (cx - 240, y + 10))

            # Descripción
            desc_lbl = self.font_sm.render(cls.DESCRIPTION, True, (160, 150, 120))
            self.screen.blit(desc_lbl, (cx - 240, y + 36))

            # Stats de clase
            stat_txt = (f"HP {'+' if cls.HP_MOD >= 0 else ''}{cls.HP_MOD}   "
                        f"ATK {'+' if cls.ATTACK_MOD >= 0 else ''}{cls.ATTACK_MOD}   "
                        f"SPD {'+' if cls.SPEED_MOD >= 0 else ''}{cls.SPEED_MOD:.1f}   "
                        f"Especial: {cls.SPECIAL_NAME}")
            stat_lbl = self.font_sm.render(stat_txt, True, (120, 110, 90))
            self.screen.blit(stat_lbl, (cx - 240, y + 56))

        hint = self.font_sm.render("ESC para salir", True, (80, 70, 55))
        self.screen.blit(hint, (cx - hint.get_width() // 2, SCREEN_H - 26))

    def _draw_world_select(self, cx: int) -> None:
        # Clase elegida
        from entities.character_class import ALL_CLASSES
        cls = ALL_CLASSES.get(self._class_id)
        if cls:
            chosen = self.font_sm.render(
                f"Clase: {cls.NAME}  |  Especial: {cls.SPECIAL_NAME}",
                True, cls.COLOR)
            self.screen.blit(chosen, (cx - chosen.get_width() // 2, 112))

        title = self.font_md.render("Elige un mundo:", True, COLOR_TEXT)
        self.screen.blit(title, (cx - title.get_width() // 2, 146))

        for i, world in enumerate(self.WORLDS):
            y   = 188 + i * 72
            box = pygame.Rect(cx - 200, y, 400, 54)
            pygame.draw.rect(self.screen, (22, 18, 14), box, border_radius=10)
            pygame.draw.rect(self.screen, world["color"], box, width=2, border_radius=10)
            lbl = self.font_md.render(f"[{i+1}]  {world['label']}", True, world["color"])
            self.screen.blit(lbl, (cx - lbl.get_width() // 2, y + 14))

        hint = self.font_sm.render("ESC para volver", True, (80, 70, 55))
        self.screen.blit(hint, (cx - hint.get_width() // 2, SCREEN_H - 26))
