# ============================================================
#  main.py  —  Punto de entrada
# ============================================================

import traceback
import pygame
from settings import SCREEN_W, SCREEN_H, FPS, TITLE
from core.error_handler    import setup_logging, log_error, crash_screen
from core.meta_progression import MetaProgression
from core.menu             import MainMenu
from core.game_loop        import GameLoop


def main() -> None:
    setup_logging()
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
    pygame.display.set_caption(TITLE)
    clock  = pygame.time.Clock()
    meta   = MetaProgression()

    try:
        while True:
            menu             = MainMenu(screen, clock, meta)
            class_id, world  = menu.run()

            if class_id is None or world is None:
                break

            game = GameLoop(screen, clock, meta=meta,
                            world=world, class_id=class_id)
            game.run()

            if not game.running:
                break

    except Exception as e:
        log_error(e, "main")
        crash_screen(screen, clock, traceback.format_exc())

    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
