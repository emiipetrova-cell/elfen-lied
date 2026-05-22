"""
Level/Environment System
Handles level design, objects, and environmental puzzles
"""

import pygame
from typing import List, Tuple
from enum import Enum
from game.constants import *

class LocationName(Enum):
    DRI = 0  # Research Institute
    KAMAKURA_BEACH = 1
    CITY_STREETS = 2

class EnvironmentalObject:
    """Objects that can be manipulated with vectors"""
    def __init__(self, x: float, y: float, width: float, height: float, obj_type: str):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.obj_type = obj_type  # "rock", "debris", "crate", etc.
        self.velocity_x = 0
        self.velocity_y = 0
        self.is_moving = False
        self.health = 100 if obj_type == "crate" else 1000
        self.color = self._get_color()
    
    def _get_color(self) -> Tuple[int, int, int]:
        """Get color based on type"""
        colors = {
            "rock": GRAY,
            "debris": (139, 69, 19),
            "crate": (101, 67, 33),
            "weapon": RED,
        }
        return colors.get(self.obj_type, WHITE)
    
    def update(self, dt: float):
        """Update object"""
        if self.is_moving:
            self.x += self.velocity_x
            self.y += self.velocity_y
            
            # Friction
            self.velocity_x *= 0.95
            self.velocity_y *= 0.95
            
            if abs(self.velocity_x) < 0.1 and abs(self.velocity_y) < 0.1:
                self.is_moving = False
                self.velocity_x = 0
                self.velocity_y = 0
    
    def apply_force(self, force_x: float, force_y: float):
        """Apply force from vector attack"""
        self.velocity_x = force_x
        self.velocity_y = force_y
        self.is_moving = True
    
    def draw(self, surface: pygame.Surface):
        """Draw object"""
        pygame.draw.rect(surface, self.color, 
                        (int(self.x), int(self.y), int(self.width), int(self.height)))
    
    def get_rect(self) -> pygame.Rect:
        """Get collision rectangle"""
        return pygame.Rect(self.x, self.y, self.width, self.height)

class Level:
    """Represents a game level"""
    def __init__(self, location: LocationName):
        self.location = location
        self.objects: List[EnvironmentalObject] = []
        self.enemies_spawned = 0
        self.total_enemies = 0
        self.background_color = BLACK
        self.setup_level()
    
    def setup_level(self):
        """Setup level based on location"""
        if self.location == LocationName.DRI:
            self._setup_dri()
        elif self.location == LocationName.KAMAKURA_BEACH:
            self._setup_beach()
        elif self.location == LocationName.CITY_STREETS:
            self._setup_city()
    
    def _setup_dri(self):
        """Setup Research Institute level"""
        self.background_color = (50, 50, 60)
        self.total_enemies = 5
        
        # Add obstacles and objects
        self.objects.append(EnvironmentalObject(200, 200, 100, 50, "crate"))
        self.objects.append(EnvironmentalObject(600, 300, 150, 30, "debris"))
        self.objects.append(EnvironmentalObject(900, 200, 80, 200, "crate"))
    
    def _setup_beach(self):
        """Setup Kamakura Beach level"""
        self.background_color = (100, 150, 200)
        self.total_enemies = 8
        
        # Add beach objects
        self.objects.append(EnvironmentalObject(300, 400, 120, 40, "rock"))
        self.objects.append(EnvironmentalObject(700, 350, 100, 60, "rock"))
        self.objects.append(EnvironmentalObject(500, 200, 80, 80, "debris"))
    
    def _setup_city(self):
        """Setup City Streets level"""
        self.background_color = (80, 80, 100)
        self.total_enemies = 10
        
        # Add urban objects
        self.objects.append(EnvironmentalObject(150, 300, 60, 150, "crate"))
        self.objects.append(EnvironmentalObject(800, 250, 100, 100, "crate"))
        self.objects.append(EnvironmentalObject(400, 500, 200, 50, "debris"))
        self.objects.append(EnvironmentalObject(950, 400, 80, 120, "crate"))
    
    def update(self, dt: float):
        """Update level"""
        for obj in self.objects:
            obj.update(dt)
    
    def draw(self, surface: pygame.Surface):
        """Draw level"""
        surface.fill(self.background_color)
        
        # Draw grid for reference
        for i in range(0, SCREEN_WIDTH, 100):
            pygame.draw.line(surface, (50, 50, 50), (i, 0), (i, SCREEN_HEIGHT))
        for i in range(0, SCREEN_HEIGHT, 100):
            pygame.draw.line(surface, (50, 50, 50), (0, i), (SCREEN_WIDTH, i))
        
        # Draw objects
        for obj in self.objects:
            obj.draw(surface)
