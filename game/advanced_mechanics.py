"""
Advanced Attack Mechanics
Phasing, Environmental Manipulation, and Special Techniques
"""

import pygame
import math
from typing import Tuple, List
from enum import Enum

class AttackMechanic(Enum):
    PHASING = 0
    ENVIRONMENTAL_BOOST = 1
    LAUNCHER = 2
    ATOMIC_VIBRATION = 3

class PhasingAttack:
    """
    Phasing: Vectors pass through enemy armor to damage internal organs
    Ignores defense and armor
    """
    def __init__(self):
        self.cooldown = 3.0
        self.last_used = 0
        self.damage = 25
        self.range = 100
    
    def can_use(self, current_time: float) -> bool:
        """Check if phasing attack is available"""
        return (current_time - self.last_used) >= self.cooldown
    
    def execute(self, player_pos: Tuple[float, float], 
                enemy_pos: Tuple[float, float], 
                current_time: float) -> Tuple[float, float]:
        """Execute phasing attack"""
        if not self.can_use(current_time):
            return (0, 0)
        
        self.last_used = current_time
        
        # Calculate direction to enemy
        dx = enemy_pos[0] - player_pos[0]
        dy = enemy_pos[1] - player_pos[1]
        distance = math.sqrt(dx**2 + dy**2)
        
        if distance > self.range:
            return (0, 0)
        
        # Calculate damage (bypasses armor)
        if distance > 0:
            return (self.damage, distance)
        return (0, 0)

class EnvironmentalBoosting:
    """
    Use vectors to boost environmental objects with tremendous speed
    Similar to DMC's projectile mechanics
    """
    def __init__(self):
        self.acceleration = 50  # Units per second squared
        self.max_speed = 30
    
    def calculate_boost(self, object_pos: Tuple[float, float],
                       target_pos: Tuple[float, float],
                       dt: float) -> Tuple[float, float]:
        """Calculate boost vector for object"""
        dx = target_pos[0] - object_pos[0]
        dy = target_pos[1] - object_pos[1]
        distance = math.sqrt(dx**2 + dy**2)
        
        if distance == 0:
            return (0, 0)
        
        # Normalize direction
        dir_x = dx / distance
        dir_y = dy / distance
        
        # Apply acceleration
        velocity_x = dir_x * self.acceleration * dt
        velocity_y = dir_y * self.acceleration * dt
        
        # Limit speed
        speed = math.sqrt(velocity_x**2 + velocity_y**2)
        if speed > self.max_speed:
            velocity_x = (velocity_x / speed) * self.max_speed
            velocity_y = (velocity_y / speed) * self.max_speed
        
        return (velocity_x, velocity_y)

class LauncherAttack:
    """
    Launcher: Launch enemies upward for aerial combos
    Similar to Dante's launcher in DMC
    """
    def __init__(self):
        self.upward_force = 25
        self.damage = 15
        self.cooldown = 2.0
        self.last_used = 0
    
    def can_use(self, current_time: float) -> bool:
        return (current_time - self.last_used) >= self.cooldown
    
    def execute(self, enemy_pos: Tuple[float, float],
                current_time: float) -> Tuple[float, float]:
        """Launch enemy upward"""
        if not self.can_use(current_time):
            return (0, 0)
        
        self.last_used = current_time
        return (0, -self.upward_force)  # Negative Y = upward

class AtomicVibration:
    """
    Atomic Vibration: Split enemies at the atomic level
    High damage, very short range
    Part of Vibration Manipulation mode
    """
    def __init__(self):
        self.damage_multiplier = 3.0
        self.range = 50
        self.splinter_effect_range = 80
    
    def calculate_damage(self, base_damage: float, distance_to_target: float) -> float:
        """Calculate damage based on distance"""
        if distance_to_target > self.range:
            return 0
        
        # Closer = more damage
        proximity_factor = 1 - (distance_to_target / self.range)
        return base_damage * self.damage_multiplier * proximity_factor

class AdvancedCombatSystem:
    """
    Advanced combat mechanics system
    """
    def __init__(self):
        self.phasing = PhasingAttack()
        self.environmental = EnvironmentalBoosting()
        self.launcher = LauncherAttack()
        self.atomic = AtomicVibration()
    
    def use_phasing(self, player_pos, enemy_pos, current_time):
        """Use phasing attack"""
        return self.phasing.execute(player_pos, enemy_pos, current_time)
    
    def use_launcher(self, enemy_pos, current_time):
        """Use launcher attack"""
        return self.launcher.execute(enemy_pos, current_time)
    
    def calculate_atomic_damage(self, base_damage, distance):
        """Calculate atomic vibration damage"""
        return self.atomic.calculate_damage(base_damage, distance)
