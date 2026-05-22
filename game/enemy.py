"""
Enemy System
Handles enemy AI, combat, and different enemy types
"""

import pygame
import math
import random
from enum import Enum
from typing import Tuple, List
from game.constants import *

class EnemyType(Enum):
    SAT_SOLDIER = 0  # Special Assault Team
    DICLONIUS_NANA = 1
    DICLONIUS_MARIKO = 2

class EnemyState(Enum):
    IDLE = 0
    CHASE = 1
    ATTACK = 2
    DEAD = 3

class Enemy:
    """Base Enemy class"""
    def __init__(self, x: float, y: float, enemy_type: EnemyType):
        self.x = x
        self.y = y
        self.width = ENEMY_SIZE
        self.height = ENEMY_SIZE
        self.health = ENEMY_HEALTH
        self.max_health = ENEMY_HEALTH
        self.speed = ENEMY_SPEED
        self.enemy_type = enemy_type
        self.state = EnemyState.IDLE
        
        # Combat
        self.attack_range = 100
        self.attack_timer = 0
        self.attack_damage = 5
        self.vector_defense = 0  # Resistance to vector attacks
        
        # AI
        self.chase_range = 200
        self.target_pos = None
        self.patrol_timer = 0
        self.patrol_points = []
        
        # Apply type-specific attributes
        self.setup_by_type()
    
    def setup_by_type(self):
        """Setup attributes based on enemy type"""
        if self.enemy_type == EnemyType.SAT_SOLDIER:
            self.health = 25
            self.max_health = 25
            self.speed = 2
            self.attack_damage = 5
            self.vector_defense = 0.2  # 20% resistance
            self.attack_range = 80
            
        elif self.enemy_type == EnemyType.DICLONIUS_NANA:
            self.health = 40
            self.max_health = 40
            self.speed = 3
            self.attack_damage = 8
            self.vector_defense = 0.5  # 50% resistance (has vectors)
            self.attack_range = 120
            
        elif self.enemy_type == EnemyType.DICLONIUS_MARIKO:
            self.health = 60
            self.max_health = 60
            self.speed = 4
            self.attack_damage = 12
            self.vector_defense = 0.7  # 70% resistance (powerful vectors)
            self.attack_range = 150
    
    def update(self, dt: float, player_pos: Tuple[float, float], enemies: List['Enemy']):
        """Update enemy"""
        if self.state == EnemyState.DEAD:
            return
        
        dx = player_pos[0] - self.x
        dy = player_pos[1] - self.y
        distance = math.sqrt(dx**2 + dy**2)
        
        # AI Logic
        if distance < self.chase_range:
            self.state = EnemyState.CHASE
            self.target_pos = player_pos
        else:
            self.state = EnemyState.IDLE
        
        # Move towards target
        if self.state == EnemyState.CHASE and self.target_pos:
            if distance > self.attack_range:
                # Chase
                move_x = (dx / distance) * self.speed
                move_y = (dy / distance) * self.speed
                self.x += move_x
                self.y += move_y
            else:
                # Attack
                self.state = EnemyState.ATTACK
                self.attack_timer = 1.0
        
        # Update attack
        if self.attack_timer > 0:
            self.attack_timer -= dt
        
        # Keep in bounds
        self.x = max(0, min(SCREEN_WIDTH - self.width, self.x))
        self.y = max(0, min(SCREEN_HEIGHT - self.height, self.y))
    
    def take_damage(self, amount: float, damage_type: str = "normal"):
        """Take damage"""
        # Apply vector defense
        if damage_type == "vector":
            amount *= (1 - self.vector_defense)
        
        self.health -= amount
        if self.health <= 0:
            self.state = EnemyState.DEAD
    
    def attack(self) -> float:
        """Return damage amount if attacking"""
        if self.attack_timer > 0.8:
            return self.attack_damage
        return 0
    
    def draw(self, surface: pygame.Surface):
        """Draw enemy"""
        if self.state == EnemyState.DEAD:
            return
        
        # Color based on type
        if self.enemy_type == EnemyType.SAT_SOLDIER:
            color = GRAY
        elif self.enemy_type == EnemyType.DICLONIUS_NANA:
            color = RED
        else:  # MARIKO
            color = DARK_RED
        
        pygame.draw.circle(surface, color, (int(self.x), int(self.y)), int(self.width / 2))
        
        # Draw health bar
        bar_width = 40
        bar_height = 4
        bar_x = self.x - bar_width / 2
        bar_y = self.y - 25
        
        pygame.draw.rect(surface, RED, (int(bar_x), int(bar_y), int(bar_width), int(bar_height)))
        health_percent = self.health / self.max_health
        pygame.draw.rect(surface, GREEN, (int(bar_x), int(bar_y), int(bar_width * health_percent), int(bar_height)))
    
    def get_rect(self) -> pygame.Rect:
        """Get collision rectangle"""
        return pygame.Rect(self.x - self.width/2, self.y - self.height/2, self.width, self.height)

class EnemyManager:
    """Manage all enemies"""
    def __init__(self):
        self.enemies: List[Enemy] = []
    
    def spawn_enemy(self, x: float, y: float, enemy_type: EnemyType):
        """Spawn an enemy"""
        self.enemies.append(Enemy(x, y, enemy_type))
    
    def update(self, dt: float, player_pos: Tuple[float, float]):
        """Update all enemies"""
        for enemy in self.enemies:
            enemy.update(dt, player_pos, self.enemies)
    
    def get_alive_enemies(self) -> List[Enemy]:
        """Get only alive enemies"""
        return [e for e in self.enemies if e.state != EnemyState.DEAD]
    
    def remove_dead(self):
        """Remove dead enemies"""
        self.enemies = self.get_alive_enemies()
    
    def draw(self, surface: pygame.Surface):
        """Draw all enemies"""
        for enemy in self.enemies:
            enemy.draw(surface)
