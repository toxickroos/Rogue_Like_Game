# ============================================================
#  core/error_handler.py  —  Manejo centralizado de errores
#  Loguea errores a archivo y muestra pantalla amigable
# ============================================================

import traceback
import logging
from pathlib import Path
from datetime import datetime

LOG_PATH = Path("roguelike_errors.log")


def setup_logging() -> None:
    """Configura el logger para escribir a archivo y consola."""
    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(LOG_PATH, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def log_error(exc: Exception, context: str = "") -> None:
    """Loguea una excepción con traceback completo."""
    msg = f"Error en {context}: {exc}\n{traceback.format_exc()}"
    logging.error(msg)


def safe_load_json(path, fallback: dict) -> dict:
    """
    Carga un JSON de forma segura.
    Si falla, loguea el error y devuelve el fallback.
    """
    import json
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        log_error(FileNotFoundError(f"No se encontró {path}"), "safe_load_json")
        return fallback
    except json.JSONDecodeError as e:
        log_error(e, f"safe_load_json({path})")
        return fallback


def run_with_handler(fn, *args, **kwargs):
    """
    Ejecuta fn(*args, **kwargs) con manejo de excepciones.
    Si crashea, loguea y relanza para que el main lo capture.
    """
    try:
        return fn(*args, **kwargs)
    except Exception as e:
        log_error(e, fn.__name__)
        raise


def crash_screen(screen, clock, error_msg: str) -> None:
    """
    Muestra una pantalla de error amigable antes de cerrar.
    Permite al jugador ver qué pasó sin que la ventana desaparezca.
    """
    import pygame
    font_md = pygame.font.SysFont("monospace", 18, bold=True)
    font_sm = pygame.font.SysFont("monospace", 13)

    running = True
    while running:
        clock.tick(30)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                running = False

        screen.fill((10, 5, 5))
        cx = screen.get_width() // 2

        title = font_md.render("¡Error inesperado!", True, (220, 60, 60))
        screen.blit(title, (cx - title.get_width() // 2, 80))

        hint = font_sm.render(
            "El error fue guardado en roguelike_errors.log", True, (160, 140, 120))
        screen.blit(hint, (cx - hint.get_width() // 2, 120))

        # Muestra las primeras líneas del error
        lines = error_msg.splitlines()[:12]
        for i, line in enumerate(lines):
            lbl = font_sm.render(line[:80], True, (180, 100, 100))
            screen.blit(lbl, (40, 160 + i * 18))

        close = font_sm.render(
            "Presiona cualquier tecla para cerrar", True, (100, 90, 70))
        screen.blit(close, (cx - close.get_width() // 2, screen.get_height() - 40))

        pygame.display.flip()
