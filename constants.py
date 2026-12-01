# Fenêtre et grille 
WINDOW_WIDTH = 1024
WINDOW_HEIGHT = 768
FPS = 60

TILE_SIZE = 64
GRID_COLS = 16
GRID_ROWS = 12

# Paramètres généraux des voitures 
CAR_WIDTH = 30
CAR_HEIGHT = 50
CAR_ACCELERATION = 200.0
CAR_REVERSE_ACCELERATION = 100.0
CAR_BRAKE_POWER = 340.0
CAR_MAX_FORWARD_SPEED = 300.0
CAR_MAX_REVERSE_SPEED = 100.0
CAR_STEERING_SPEED = 115.0
CAR_RADIUS = 16

TOTAL_LAPS = 3
SAVE_PATH = "save/progress.json"


class GameState:
    MENU = "menu"
    CIRCUIT_SELECTION = "circuit_selection"
    RACING = "racing"
    PAUSED = "paused"
    FINISHED = "finished"


#  Couleurs de l'interface 
COLOR_BG = (15, 15, 25)
COLOR_TEXT = (240, 240, 240)
COLOR_MUTED = (150, 150, 170)
COLOR_ACCENT = (255, 200, 0)
COLOR_PANEL = (30, 30, 50)
COLOR_PANEL_BORDER = (60, 60, 100)

# Couleurs des terrains 
COLOR_ROAD = (68, 72, 82)
COLOR_ROAD_LINE = (230, 220, 170)
COLOR_GRASS = (65, 145, 75)
COLOR_DIRT = (139, 86, 45)
COLOR_ICE = (170, 225, 240)
COLOR_VOID = (13, 14, 23)
COLOR_WALL = (75, 78, 88)


# Chaque terrain agit différemment sur la voiture
# drift_friction : ralentissement pendant un dérapage
# drift_threshold : seuil à partir duquel la voiture commence à déraper
TERRAIN_PROPERTIES = {
    "road": {
        "acceleration": 1,
        "speed_factor": 1,
        "traction": 7.5,
        "rolling_friction": 1.8,
        "drift_friction": 3.7,
        "drift_threshold": 42.0,
    },
    "grass": {
        "acceleration": 0.48,
        "speed_factor": 0.52,
        "traction": 3.7,
        "rolling_friction": 3.8,
        "drift_friction": 4.7,
        "drift_threshold": 23.0,
    },
    "dirt": {
        "acceleration": 0.72,
        "speed_factor": 0.76,
        "traction": 3.0,
        "rolling_friction": 2.8,
        "drift_friction": 2.4,
        "drift_threshold": 18.0,
    },
    "ice": {
        "acceleration": 0.32,
        "speed_factor": 0.92,
        "traction": 0.65,
        "rolling_friction": 0.15,
        "drift_friction": 0.08,
        "drift_threshold": 5.0,
    },
    "void": {
        "acceleration": 0,
        "speed_factor": 0,
        "traction": 0.0,
        "rolling_friction": 0.0,
        "drift_friction": 0.0,
        "drift_threshold": 0.0,
    },
}


