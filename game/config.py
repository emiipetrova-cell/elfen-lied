"""
Game Configuration and Balancing
Easily adjust game mechanics and difficulty
"""

from dataclasses import dataclass
from enum import Enum

class Difficulty(Enum):
    EASY = 0
    NORMAL = 1
    HARD = 2
    NIGHTMARE = 3

@dataclass
class GameConfig:
    """Game configuration settings"""
    
    # Display
    screen_width: int = 1280
    screen_height: int = 720
    fps: int = 60
    
    # Difficulty
    difficulty: Difficulty = Difficulty.NORMAL
    
    # Player Settings
    player_speed: float = 5.0
    player_base_health: float = 100
    player_invulnerability_frames: float = 0.5
    
    # Combat Balance
    style_meter_max: float = 100
    style_decay_rate: float = 0.5
    combo_timeout: float = 5.0
    base_damage: float = 10
    
    # Vibration Mode (DNA Voice)
    vibration_duration: float = 10.0
    vibration_health_drain: float = 2.0
    vibration_damage_multiplier: float = 2.0
    
    # Enemy Settings
    enemy_base_speed: float = 2.0
    enemy_base_health: float = 30
    enemy_spawn_delay: float = 2.0
    
    # Wave Settings
    max_waves: int = 5
    initial_enemies_per_wave: int = 3
    enemies_per_wave_scaling: int = 1
    
    # Vector System
    vector_count: int = 8
    vector_length: float = 100
    
    def apply_difficulty(self):
        """Apply difficulty settings"""
        multiplier = {
            Difficulty.EASY: 0.6,
            Difficulty.NORMAL: 1.0,
            Difficulty.HARD: 1.4,
            Difficulty.NIGHTMARE: 2.0
        }[self.difficulty]
        
        # Adjust enemy stats
        self.enemy_base_health *= multiplier
        self.enemy_base_speed *= (0.8 + multiplier * 0.2)
        
        # Adjust player stats
        self.base_damage *= (1.2 - multiplier * 0.1)
        
        return self

# Global configuration instance
config = GameConfig()
config.apply_difficulty()

def get_config() -> GameConfig:
    """Get the global game configuration"""
    return config

def set_difficulty(difficulty: Difficulty):
    """Change game difficulty"""
    global config
    config.difficulty = difficulty
    config.apply_difficulty()

def reset_config():
    """Reset configuration to defaults"""
    global config
    config = GameConfig()
    config.apply_difficulty()
