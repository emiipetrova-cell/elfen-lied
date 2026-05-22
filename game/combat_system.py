"""
Combat System
Handles Style Meter, Combos, and Attack Types
"""

import pygame
from enum import Enum
from typing import List
import time

class AttackType(Enum):
    MELEE = 0
    VECTOR_GRAB = 1
    VIBRATION = 2
    ENVIRONMENTAL = 3

class CombatStyle(Enum):
    LUCY = 0      # Balanced, aggressive
    NYU = 1       # Evasive, faster, lower damage
    DNA_VOICE = 2 # Power style, health drain

class CombatSystem:
    """Manages combat mechanics"""
    def __init__(self):
        self.style_meter = 0
        self.style_meter_max = 100
        self.style_meter_decay = 0.5
        self.combo_counter = 0
        self.last_attack_time = 0
        self.combo_timeout = 5
        self.current_style = CombatStyle.LUCY
        self.attack_history: List[AttackType] = []
        
    def update(self, dt: float):
        """Update combat system"""
        current_time = time.time()
        
        # Decay style meter
        self.style_meter = max(0, self.style_meter - self.style_meter_decay * dt)
        
        # Reset combo if timeout exceeded
        if current_time - self.last_attack_time > self.combo_timeout:
            self.combo_counter = 0
    
    def register_attack(self, attack_type: AttackType):
        """Register an attack and build style meter"""
        current_time = time.time()
        
        # Reset combo if too much time passed
        if current_time - self.last_attack_time > self.combo_timeout:
            self.combo_counter = 0
        
        # Add to combo
        self.combo_counter += 1
        self.attack_history.append(attack_type)
        
        # Calculate style bonus based on diversity
        style_bonus = 10
        if self.has_diverse_attacks():
            style_bonus += 20
        if self.has_vibration_attack():
            style_bonus += 15
        
        self.style_meter = min(self.style_meter_max, self.style_meter + style_bonus)
        self.last_attack_time = current_time
    
    def has_diverse_attacks(self) -> bool:
        """Check if recent attacks use different types"""
        if len(self.attack_history) < 2:
            return False
        recent = self.attack_history[-3:]
        return len(set(recent)) > 1
    
    def has_vibration_attack(self) -> bool:
        """Check if vibration attack was used"""
        return AttackType.VIBRATION in self.attack_history[-3:] if len(self.attack_history) > 0 else False
    
    def get_style_rank(self) -> str:
        """Get style meter rank (like DMC)"""
        if self.style_meter < 20:
            return "D"
        elif self.style_meter < 40:
            return "C"
        elif self.style_meter < 60:
            return "B"
        elif self.style_meter < 80:
            return "A"
        else:
            return "S"
    
    def set_combat_style(self, style: CombatStyle):
        """Change combat style"""
        self.current_style = style
        self.combo_counter = 0
        self.style_meter = 0
    
    def get_damage_multiplier(self) -> float:
        """Get damage multiplier based on style meter and selected style"""
        base_multiplier = self.style_meter / self.style_meter_max
        
        if self.current_style == CombatStyle.LUCY:
            return 1.0 + base_multiplier * 0.5
        elif self.current_style == CombatStyle.NYU:
            return 1.0 + base_multiplier * 0.3  # Lower damage
        elif self.current_style == CombatStyle.DNA_VOICE:
            return 1.0 + base_multiplier * 0.8  # Higher damage
        
        return 1.0
