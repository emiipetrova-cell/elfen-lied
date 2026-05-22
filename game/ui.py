"""
UI/HUD System
Display game information to player
"""

import pygame
from game.constants import *
from game.combat_system import CombatStyle

class UI:
    """Handles UI rendering"""
    def __init__(self):
        self.font_large = pygame.font.Font(None, 48)
        self.font_medium = pygame.font.Font(None, 32)
        self.font_small = pygame.font.Font(None, 24)
    
    def draw_hud(self, surface: pygame.Surface, player):
        """Draw heads-up display"""
        # Health
        self._draw_health(surface, player.health, player.max_health)
        
        # Style Meter
        self._draw_style_meter(surface, player.combat_system)
        
        # Combo Counter
        self._draw_combo(surface, player.combat_system.combo_counter)
        
        # Current Form
        self._draw_current_form(surface, player.current_form)
        
        # Vibration Status
        if player.vibration_active:
            self._draw_vibration_status(surface, player.vibration_timer, player.max_vibration_duration)
        
        # Instructions
        self._draw_instructions(surface)
    
    def _draw_health(self, surface: pygame.Surface, health: float, max_health: float):
        """Draw health bar"""
        bar_width = 200
        bar_height = 20
        bar_x = 20
        bar_y = 20
        
        # Border
        pygame.draw.rect(surface, WHITE, (bar_x - 2, bar_y - 2, bar_width + 4, bar_height + 4), 2)
        
        # Background
        pygame.draw.rect(surface, BLACK, (bar_x, bar_y, bar_width, bar_height))
        
        # Health
        health_percent = health / max_health
        pygame.draw.rect(surface, RED, (bar_x, bar_y, bar_width * health_percent, bar_height))
        
        # Text
        health_text = self.font_small.render(f"HP: {int(health)}/{int(max_health)}", True, WHITE)
        surface.blit(health_text, (bar_x, bar_y + bar_height + 5))
    
    def _draw_style_meter(self, surface: pygame.Surface, combat_system):
        """Draw style meter"""
        bar_width = 200
        bar_height = 30
        bar_x = SCREEN_WIDTH - bar_width - 20
        bar_y = 20
        
        # Border
        pygame.draw.rect(surface, PURPLE, (bar_x - 2, bar_y - 2, bar_width + 4, bar_height + 4), 2)
        
        # Background
        pygame.draw.rect(surface, BLACK, (bar_x, bar_y, bar_width, bar_height))
        
        # Style meter
        style_percent = combat_system.style_meter / combat_system.style_meter_max
        pygame.draw.rect(surface, PURPLE, (bar_x, bar_y, bar_width * style_percent, bar_height))
        
        # Style rank
        rank = combat_system.get_style_rank()
        rank_text = self.font_large.render(rank, True, PURPLE)
        surface.blit(rank_text, (bar_x + bar_width + 10, bar_y + 5))
        
        # Label
        label = self.font_small.render("STYLE", True, PURPLE)
        surface.blit(label, (bar_x, bar_y - 25))
    
    def _draw_combo(self, surface: pygame.Surface, combo_count: int):
        """Draw combo counter"""
        if combo_count > 0:
            combo_text = self.font_large.render(f"COMBO x{combo_count}", True, YELLOW)
            text_rect = combo_text.get_rect()
            text_rect.center = (SCREEN_WIDTH // 2, 50)
            surface.blit(combo_text, text_rect)
    
    def _draw_current_form(self, surface: pygame.Surface, form: CombatStyle):
        """Draw current combat style"""
        form_names = {
            CombatStyle.LUCY: "Lucy - Balanced",
            CombatStyle.NYU: "Nyu - Evasive",
            CombatStyle.DNA_VOICE: "DNA Voice - Power"
        }
        
        form_text = self.font_small.render(f"Form: {form_names[form]}", True, WHITE)
        surface.blit(form_text, (20, SCREEN_HEIGHT - 40))
    
    def _draw_vibration_status(self, surface: pygame.Surface, timer: float, max_duration: float):
        """Draw vibration mode status"""
        bar_width = 150
        bar_height = 15
        bar_x = SCREEN_WIDTH // 2 - bar_width // 2
        bar_y = 100
        
        # Border
        pygame.draw.rect(surface, PURPLE, (bar_x - 2, bar_y - 2, bar_width + 4, bar_height + 4), 2)
        
        # Background
        pygame.draw.rect(surface, BLACK, (bar_x, bar_y, bar_width, bar_height))
        
        # Vibration remaining
        vibration_percent = timer / max_duration
        pygame.draw.rect(surface, PURPLE, (bar_x, bar_y, bar_width * vibration_percent, bar_height))
        
        # Label
        label = self.font_small.render("VIBRATION MODE", True, PURPLE)
        label_rect = label.get_rect()
        label_rect.centerx = SCREEN_WIDTH // 2
        label_rect.bottom = bar_y - 5
        surface.blit(label, label_rect)
    
    def _draw_instructions(self, surface: pygame.Surface):
        """Draw control instructions"""
        instructions = [
            "WASD: Move | LClick: Attack | RClick: Vector Snatch",
            "E: Vibration Mode | Q: Switch Form | ESC: Menu"
        ]
        
        for i, instruction in enumerate(instructions):
            text = self.font_small.render(instruction, True, GRAY)
            surface.blit(text, (20, SCREEN_HEIGHT - 80 + i * 25))
    
    def draw_menu(self, surface: pygame.Surface):
        """Draw main menu"""
        surface.fill(BLACK)
        
        # Title
        title = self.font_large.render("ELFEN LIED - DMC Style", True, PURPLE)
        title_rect = title.get_rect()
        title_rect.center = (SCREEN_WIDTH // 2, 100)
        surface.blit(title, title_rect)
        
        # Menu options
        options = [
            "Press SPACE to Start",
            "1: Lucy (Balanced)",
            "2: Nyu (Evasive)",
            "3: DNA Voice (Power)",
            "ESC: Quit"
        ]
        
        for i, option in enumerate(options):
            text = self.font_medium.render(option, True, WHITE)
            text_rect = text.get_rect()
            text_rect.center = (SCREEN_WIDTH // 2, 250 + i * 60)
            surface.blit(text, text_rect)
    
    def draw_game_over(self, surface: pygame.Surface):
        """Draw game over screen"""
        surface.fill(BLACK)
        
        text = self.font_large.render("GAME OVER", True, RED)
        text_rect = text.get_rect()
        text_rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        surface.blit(text, text_rect)
        
        restart = self.font_medium.render("Press SPACE to Restart or ESC to Quit", True, WHITE)
        restart_rect = restart.get_rect()
        restart_rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100)
        surface.blit(restart, restart_rect)
