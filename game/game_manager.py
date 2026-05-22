"""
Main Game Manager
Orchestrates all game systems
"""

import pygame
import math
from typing import Tuple
from game.constants import *
from game.player import Player
from game.enemy import EnemyManager, EnemyType
from game.level import Level, LocationName
from game.ui import UI
from game.combat_system import CombatStyle, AttackType

class GameManager:
    """Main game controller"""
    def __init__(self, width: int, height: int, fps: int):
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Elfen Lied - DMC Style")
        self.clock = pygame.time.Clock()
        self.fps = fps
        self.running = True
        self.state = GameState.MENU
        
        # Game systems
        self.player = None
        self.enemy_manager = None
        self.level = None
        self.ui = UI()
        
        # Game variables
        self.wave = 0
        self.enemies_killed = 0
        self.current_location = LocationName.DRI
        
        self.init_game()
    
    def init_game(self):
        """Initialize a new game"""
        self.player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.enemy_manager = EnemyManager()
        self.level = Level(self.current_location)
        self.wave = 0
        self.enemies_killed = 0
        self.spawn_wave()
    
    def spawn_wave(self):
        """Spawn a wave of enemies"""
        self.wave += 1
        
        # Calculate enemies for this wave
        num_enemies = 3 + self.wave
        
        for i in range(num_enemies):
            # Random spawn locations at edges
            if i % 3 == 0:
                x = 100
                y = 50 + (i % 2) * (SCREEN_HEIGHT - 100)
            elif i % 3 == 1:
                x = SCREEN_WIDTH - 100
                y = 50 + (i % 2) * (SCREEN_HEIGHT - 100)
            else:
                x = 100 + (i % 2) * (SCREEN_WIDTH - 200)
                y = 100 if i % 2 == 0 else SCREEN_HEIGHT - 100
            
            # Spawn different enemy types
            if self.wave == 1:
                enemy_type = EnemyType.SAT_SOLDIER
            elif self.wave == 2:
                enemy_type = EnemyType.DICLONIUS_NANA if i % 2 == 0 else EnemyType.SAT_SOLDIER
            else:
                enemy_type = [EnemyType.SAT_SOLDIER, EnemyType.DICLONIUS_NANA, EnemyType.DICLONIUS_MARIKO][i % 3]
            
            self.enemy_manager.spawn_enemy(x, y, enemy_type)
    
    def handle_input(self):
        """Handle user input"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            if event.type == pygame.KEYDOWN:
                if self.state == GameState.MENU:
                    if event.key == pygame.K_SPACE:
                        self.state = GameState.PLAYING
                    elif event.key == pygame.K_1:
                        self.player.set_form(CombatStyle.LUCY)
                        self.state = GameState.PLAYING
                    elif event.key == pygame.K_2:
                        self.player.set_form(CombatStyle.NYU)
                        self.state = GameState.PLAYING
                    elif event.key == pygame.K_3:
                        self.player.set_form(CombatStyle.DNA_VOICE)
                        self.state = GameState.PLAYING
                    elif event.key == pygame.K_ESCAPE:
                        self.running = False
                
                elif self.state == GameState.PLAYING:
                    if event.key == pygame.K_ESCAPE:
                        self.state = GameState.PAUSED
                    elif event.key == pygame.K_q:
                        # Switch form
                        forms = [CombatStyle.LUCY, CombatStyle.NYU, CombatStyle.DNA_VOICE]
                        current_idx = forms.index(self.player.current_form)
                        next_form = forms[(current_idx + 1) % len(forms)]
                        self.player.set_form(next_form)
                    elif event.key == pygame.K_e:
                        # Activate vibration mode
                        if not self.player.vibration_active:
                            self.player.activate_vibration()
                        else:
                            self.player.deactivate_vibration()
                
                elif self.state == GameState.GAME_OVER:
                    if event.key == pygame.K_SPACE:
                        self.init_game()
                        self.state = GameState.PLAYING
                    elif event.key == pygame.K_ESCAPE:
                        self.running = False
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if self.state == GameState.PLAYING:
                    mouse_pos = pygame.mouse.get_pos()
                    
                    if event.button == 1:  # Left click - basic attack
                        self.player.basic_attack()
                        self.process_attack()
                    
                    elif event.button == 3:  # Right click - vector snatch
                        closest_enemy = self.find_closest_enemy(mouse_pos)
                        if closest_enemy:
                            new_pos = self.player.vector_snatch(closest_enemy.get_rect().center)
                            closest_enemy.x = new_pos[0]
                            closest_enemy.y = new_pos[1]
    
    def process_attack(self):
        """Process player attack on enemies"""
        damage_multiplier = self.player.combat_system.get_damage_multiplier()
        
        for enemy in self.enemy_manager.get_alive_enemies():
            distance = math.sqrt((enemy.x - self.player.x)**2 + (enemy.y - self.player.y)**2)
            
            # Check if enemy is in attack range
            if distance < self.player.attack_range:
                base_damage = 10
                
                # Apply vibration bonus
                if self.player.vibration_active:
                    base_damage *= 2
                
                final_damage = base_damage * damage_multiplier
                enemy.take_damage(final_damage, "vector" if self.player.vibration_active else "normal")
                
                # Environmental damage - knock objects around
                for obj in self.level.objects:
                    obj_distance = math.sqrt((obj.x - enemy.x)**2 + (obj.y - enemy.y)**2)
                    if obj_distance < 100:
                        angle = math.atan2(obj.y - enemy.y, obj.x - enemy.x)
                        force = 10 * damage_multiplier
                        obj.apply_force(math.cos(angle) * force, math.sin(angle) * force)
    
    def find_closest_enemy(self, pos: Tuple[float, float]):
        """Find closest enemy to position"""
        closest = None
        closest_distance = float('inf')
        
        for enemy in self.enemy_manager.get_alive_enemies():
            distance = math.sqrt((enemy.x - pos[0])**2 + (enemy.y - pos[1])**2)
            if distance < closest_distance:
                closest_distance = distance
                closest = enemy
        
        return closest
    
    def update(self, dt: float):
        """Update game state"""
        if self.state != GameState.PLAYING:
            return
        
        # Handle input
        keys = pygame.key.get_pressed()
        self.player.handle_input(keys)
        
        # Update systems
        self.player.update(dt)
        self.enemy_manager.update(dt, (self.player.x, self.player.y))
        self.level.update(dt)
        
        # Enemy attacks on player
        for enemy in self.enemy_manager.get_alive_enemies():
            distance = math.sqrt((enemy.x - self.player.x)**2 + (enemy.y - self.player.y)**2)
            if distance < 80:
                damage = enemy.attack()
                if damage > 0:
                    self.player.take_damage(damage)
        
        # Remove dead enemies
        self.enemy_manager.remove_dead()
        self.enemies_killed += len([e for e in self.enemy_manager.enemies if e.state.name == "DEAD"])
        
        # Check victory condition
        if len(self.enemy_manager.get_alive_enemies()) == 0:
            if self.wave < 5:
                self.spawn_wave()
            else:
                self.state = GameState.VICTORY
        
        # Check defeat condition
        if self.player.health <= 0:
            self.state = GameState.GAME_OVER
    
    def draw(self):
        """Draw game"""
        # Draw level background and objects
        self.level.draw(self.screen)
        
        if self.state == GameState.MENU:
            self.ui.draw_menu(self.screen)
        
        elif self.state == GameState.PLAYING:
            # Draw game elements
            self.enemy_manager.draw(self.screen)
            self.player.draw(self.screen)
            
            # Draw UI
            self.ui.draw_hud(self.screen, self.player)
        
        elif self.state == GameState.GAME_OVER:
            self.ui.draw_game_over(self.screen)
        
        elif self.state == GameState.VICTORY:
            self.screen.fill(BLACK)
            victory_text = self.ui.font_large.render("VICTORY!", True, GREEN)
            victory_rect = victory_text.get_rect()
            victory_rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
            self.screen.blit(victory_text, victory_rect)
        
        pygame.display.flip()
    
    def run(self):
        """Main game loop"""
        while self.running:
            dt = self.clock.tick(self.fps) / 1000.0
            
            self.handle_input()
            self.update(dt)
            self.draw()
