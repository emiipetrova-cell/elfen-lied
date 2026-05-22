# Game Constants and Configuration

# Screen Settings
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
PURPLE = (255, 0, 255)
GRAY = (128, 128, 128)
DARK_RED = (139, 0, 0)

# Player Settings
PLAYER_SPEED = 5
PLAYER_SIZE = 50
PLAYER_HEALTH = 100
VECTOR_LENGTH = 100
VECTOR_COUNT = 8

# Combat Settings
STYLE_METER_MAX = 100
STYLE_METER_DECAY = 0.5
COMBO_TIMEOUT = 5  # seconds
ATTACK_COOLDOWN = 0.3

# Vibration Mode (DNA Voice)
VIBRATION_DRAIN_RATE = 2
VIBRATION_DURATION = 10

# Enemy Settings
ENEMY_SPEED = 2
ENEMY_SIZE = 40
ENEMY_HEALTH = 30

# Game States
class GameState(Enum):
    MENU = 0
    PLAYING = 1
    PAUSED = 2
    GAME_OVER = 3
    VICTORY = 4
