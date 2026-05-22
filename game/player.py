"""
Player/Character System
"""

import pygame
import math
from typing import Tuple
from game.vector_system import VectorSystem
from game.combat_system import CombatSystem, CombatStyle, AttackType
from game.constants import *

class Player:
    """Lucy and alternate character forms"""
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
        self.width = PLAYER_SIZE
        self.height = PLAYER_SIZE
        self.health = PLAYER_HEALTH
        self.max_health = PLAYER_HEALTH
        self.speed = PLAYER_SPEED
        
        # Combat systems
        self.vector_system = VectorSystem(VECTOR_COUNT, VECTOR_LENGTH)
        self.combat_system = CombatSystem()
        
        # Movement
        self.velocity_x = 0
        self.velocity_y = 0
        self.direction = 0  # Angle facing
        
        # Attack state
        self.is_attacking = False
        self.attack_timer = 0
        self.attack_range = 150
        
        # Vibration Mode (DNA Voice)
        self.vibration_active = False
        self.vibration_timer = 0
        self.max_vibration_duration = VIBRATION_DURATION
        
        # Style-specific attributes
        self.current_form = CombatStyle.LUCY
        self.invulnerability_timer = 0
        
    def update(self, dt: float):
        """Update player state"""
        # Update position
        self.x += self.velocity_x * self.speed
        self.y += self.velocity_y * self.speed
        
        # Keep in bounds
        self.x = max(0, min(SCREEN_WIDTH - self.width, self.x))
        self.y = max(0, min(SCREEN_HEIGHT - self.height, self.y))
        
        # Update systems
        self.vector_system.update(dt, (self.x, self.y))
        self.combat_system.update(dt)
        
        # Update attack
        if self.is_attacking:
            self.attack_timer -= dt
            if self.attack_timer <= 0:
                self.is_attacking = False
        
        # Handle vibration mode
        if self.vibration_active:
            self.vibration_timer -= dt
            health_drain = VIBRATION_DRAIN_RATE * dt
            self.health -= health_drain
            
            if self.vibration_timer <= 0 or self.health <= 0:
                self.deactivate_vibration()
        
        # Invulnerability
        if self.invulnerability_timer > 0:
            self.invulnerability_timer -= dt
    
    def handle_input(self, keys):
        """Handle keyboard input"""
        self.velocity_x = 0
        self.velocity_y = 0
        
        # Movement
        if keys[pygame.K_w]:
            self.velocity_y = -1
            self.direction = -math.pi / 2
        if keys[pygame.K_s]:
            self.velocity_y = 1
            self.direction = math.pi / 2
        if keys[pygame.K_a]:
            self.velocity_x = -1
            self.direction = math.pi
        if keys[pygame.K_d]:
            self.velocity_x = 1
            self.direction = 0
        
        # Normalize diagonal movement
        if self.velocity_x != 0 and self.velocity_y != 0:
            self.velocity_x *= 0.707
            self.velocity_y *= 0.707
    
    def basic_attack(self):
        """Basic melee attack with vectors"""
        if not self.is_attacking:
            self.is_attacking = True
            self.attack_timer = 0.5
            self.combat_system.register_attack(AttackType.MELEE)
    
    def vector_snatch(self, target_pos: Tuple[float, float]):
        """Vector Snatch - pull enemy towards player"""
        self.combat_system.register_attack(AttackType.VECTOR_GRAB)
        return self.vector_system.vector_snatch(target_pos, (self.x, self.y))
    
    def activate_vibration(self):
        """Activate vibration mode (DNA Voice - Power Style)"""
        if not self.vibration_active and self.health > 20:
            self.vibration_active = True
            self.vibration_timer = self.max_vibration_duration
            self.vector_system.activate_vibration()
            self.combat_system.register_attack(AttackType.VIBRATION)
    
    def deactivate_vibration(self):
        """Deactivate vibration mode"""
        self.vibration_active = False
        self.vector_system.deactivate_vibration()
    
    def set_form(self, form: CombatStyle):
        """Switch combat style"""
        self.current_form = form
        self.combat_system.set_combat_style(form)
        
        # Apply form-specific changes
        if form == CombatStyle.LUCY:
            self.speed = PLAYER_SPEED
        elif form == CombatStyle.NYU:
            self.speed = PLAYER_SPEED * 1.3  # Faster
        elif form == CombatStyle.DNA_VOICE:
            self.speed = PLAYER_SPEED * 0.8  # Slower but powerful
    
    def take_damage(self, amount: float):
        """Take damage"""
        if self.invulnerability_timer <= 0:
            self.health -= amount
            self.invulnerability_timer = 0.5  # Invulnerability frames
    
    def heal(self, amount: float):
        """Heal"""
        self.health = min(self.max_health, self.health + amount)
    
    def draw(self, surface: pygame.Surface):
        """Draw player"""
        # Flickering effect during invulnerability
        if self.invulnerability_timer > 0 and int(self.invulnerability_timer * 10) % 2 == 0:
            return
        
        # Draw player body
        color = PURPLE if self.vibration_active else BLUE
        pygame.draw.circle(surface, color, (int(self.x), int(self.y)), int(self.width / 2))
        
        # Draw direction indicator
        dir_x = self.x + math.cos(self.direction) * 25
        dir_y = self.y + math.sin(self.direction) * 25
        pygame.draw.line(surface, WHITE, (int(self.x), int(self.y)), (int(dir_x), int(dir_y)), 2)
        
        # Draw vectors
        self.vector_system.draw(surface, (self.x, self.y), self.vibration_active)
        
        # Draw health bar
        bar_width = 60
        bar_height = 8
        bar_x = self.x - bar_width / 2
        bar_y = self.y - 40
        
        pygame.draw.rect(surface, RED, (int(bar_x), int(bar_y), int(bar_width), int(bar_height)))
        health_percent = self.health / self.max_health
        pygame.draw.rect(surface, GREEN, (int(bar_x), int(bar_y), int(bar_width * health_percent), int(bar_height)))
    
    def get_rect(self) -> pygame.Rect:
        """Get collision rectangle"""
        return pygame.Rect(self.x - self.width/2, self.y - self.height/2, self.width, self.height)
