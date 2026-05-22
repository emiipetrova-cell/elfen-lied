"""
Elfen Lied: DMC-Style Action Game
Main entry point for the game
"""

import pygame
import sys
from enum import Enum
from game.game_manager import GameManager
from game.constants import SCREEN_WIDTH, SCREEN_HEIGHT, FPS

def main():
    """Main game loop"""
    pygame.init()
    
    # Create game manager
    game = GameManager(SCREEN_WIDTH, SCREEN_HEIGHT, FPS)
    
    # Run game
    game.run()
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
