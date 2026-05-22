"""
Vector Mechanics System
Handles invisible hands/tentacles that Lucy uses for attacks
"""

import pygame
import math
from typing import List, Tuple
from enum import Enum

class VectorState(Enum):
    IDLE = 0
    ATTACKING = 1
    GRABBING = 2
    VIBRATING = 3

class Vector:
    """Individual vector/tentacle"""
    def __init__(self, angle: float, length: float = 100):
        self.angle = angle
        self.length = length
        self.base_length = length
        self.state = VectorState.IDLE
        self.target = None
        self.vibration_intensity = 0
        self.rotation_speed = 0
        
    def update(self, dt: float, player_pos: Tuple[float, float]):
        """Update vector state"""
        if self.state == VectorState.VIBRATING:
            self.vibration_intensity = min(1.0, self.vibration_intensity + dt * 2)
            self.length = self.base_length * (1 + self.vibration_intensity * 0.3)
        else:
            self.vibration_intensity = max(0, self.vibration_intensity - dt)
            self.length = self.base_length + self.vibration_intensity * 30
            
    def get_tip_position(self, player_pos: Tuple[float, float]) -> Tuple[float, float]:
        """Calculate tip position of vector"""
        x = player_pos[0] + math.cos(self.angle) * self.length
        y = player_pos[1] + math.sin(self.angle) * self.length
        return (x, y)
    
    def draw(self, surface: pygame.Surface, player_pos: Tuple[float, float], visible: bool = False):
        """Draw the vector (invisible by default, visible when vibrating)"""
        tip_pos = self.get_tip_position(player_pos)
        
        if visible or self.vibration_intensity > 0.5:
            color_intensity = int(255 * self.vibration_intensity)
            color = (color_intensity, 100, 255)
            pygame.draw.line(surface, color, player_pos, tip_pos, 3)
        else:
            # Draw subtle outline when inactive
            pygame.draw.line(surface, (100, 100, 200), player_pos, tip_pos, 1)

class VectorSystem:
    """Manages Lucy's vectors/invisible hands"""
    def __init__(self, count: int = 8, length: float = 100):
        self.vectors: List[Vector] = []
        self.count = count
        self.base_length = length
        self.setup_vectors()
        self.vibration_active = False
        self.vibration_timer = 0
        
    def setup_vectors(self):
        """Initialize vectors around the player"""
        self.vectors = []
        angle_step = 2 * math.pi / self.count
        for i in range(self.count):
            angle = i * angle_step
            self.vectors.append(Vector(angle, self.base_length))
    
    def update(self, dt: float, player_pos: Tuple[float, float]):
        """Update all vectors"""
        for vector in self.vectors:
            vector.update(dt, player_pos)
    
    def activate_vibration(self):
        """Activate vibration mode (similar to Devil Trigger)"""
        self.vibration_active = True
        for vector in self.vectors:
            vector.state = VectorState.VIBRATING
    
    def deactivate_vibration(self):
        """Deactivate vibration mode"""
        self.vibration_active = False
        for vector in self.vectors:
            vector.state = VectorState.IDLE
    
    def vector_snatch(self, target_pos: Tuple[float, float], player_pos: Tuple[float, float]) -> Tuple[float, float]:
        """Vector Snatch mechanic - pull enemy towards player or vice versa"""
        dx = target_pos[0] - player_pos[0]
        dy = target_pos[1] - player_pos[1]
        distance = math.sqrt(dx**2 + dy**2)
        
        if distance < self.base_length:
            return target_pos
        
        # Move target towards player
        if distance > 0:
            move_distance = 5
            new_x = target_pos[0] - (dx / distance) * move_distance
            new_y = target_pos[1] - (dy / distance) * move_distance
            return (new_x, new_y)
        
        return target_pos
    
    def get_attack_vectors(self) -> List[Vector]:
        """Get vectors ready for attacking"""
        return self.vectors
    
    def draw(self, surface: pygame.Surface, player_pos: Tuple[float, float], visible: bool = False):
        """Draw all vectors"""
        for vector in self.vectors:
            vector.draw(surface, player_pos, visible or self.vibration_active)
