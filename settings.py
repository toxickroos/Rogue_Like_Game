# ============================================================
#  settings.py  —  Constantes globales del juego
#  Edita aquí sin tocar lógica en otros archivos
# ============================================================

# --- Pantalla ---
SCREEN_W   = 960
SCREEN_H   = 640
FPS        = 60
TITLE      = "Roguelike — Asia Antigua"

# --- Tile / grid ---
TILE_SIZE  = 32          # Cada celda de la sala mide 32x32 px

# --- Colores base (R, G, B) ---
COLOR_BG        = (18,  14,  10)   # Fondo negro cálido
COLOR_FLOOR     = (45,  38,  28)   # Suelo tierra oscura
COLOR_WALL      = (90,  72,  50)   # Pared madera/piedra
COLOR_PLAYER    = (220, 190, 120)  # Jugador: dorado
COLOR_ENEMY     = (180,  60,  60)  # Enemigo: rojo oscuro
COLOR_HP_BAR    = (200,  50,  50)  # Barra de vida: rojo
COLOR_HP_BG     = (60,   20,  20)  # Fondo barra de vida
COLOR_TEXT      = (230, 220, 200)  # Texto HUD
COLOR_HIGHLIGHT = (255, 220,  80)  # Selección / daño

# --- Jugador ---
PLAYER_SPEED    = 3      # píxeles por frame
PLAYER_HP       = 100
PLAYER_ATTACK   = 15
PLAYER_SIZE     = 28     # ancho/alto del sprite temporal

# --- Enemigo base ---
ENEMY_SPEED     = 1
ENEMY_HP        = 40
ENEMY_ATTACK    = 8
ENEMY_SIZE      = 28
ENEMY_AGGRO_DIST = 200   # distancia en px a la que persigue al jugador

# --- Combate ---
ATTACK_RANGE    = 48     # distancia máxima para golpear (px)
ATTACK_COOLDOWN = 500    # milisegundos entre ataques

# --- Sala ---
ROOM_COLS       = 25     # columnas de tiles
ROOM_ROWS       = 16     # filas de tiles
WALL_THICKNESS  = 1      # grosor del borde en tiles
