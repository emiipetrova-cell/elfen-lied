# Elfen Lied: DMC-Style Action Game

A Python-based action game combining Devil May Cry's dynamic combat system with Elfen Lied's unique supernatural mechanics.

## Features

### Combat System
- **Basic Melee Attacks**: Quick strikes using invisible vectors (hands)
- **Vector Snatch**: Pull enemies toward you or grab them from distance
- **Style Meter**: Build your style rank (D to S) by diversifying attacks
- **Vibration Mode**: Activate DNA Voice form for explosive power (costs health)
- **Environmental Combat**: Use vector forces to hurl objects at enemies

### Character Forms
- **Lucy (Balanced)**: Standard combat - good damage, balanced speed
- **Nyu (Evasive)**: Faster movement, better dodge, lower damage
- **DNA Voice (Power)**: Maximum range and damage, but drains health each movement

### Enemy Types
- **SAT Soldiers**: Basic enemies with vector defense
- **Nana**: Diclonius with medium combat ability
- **Mariko**: Boss-level Diclonius with powerful vectors

### Locations
- Research Institute (DRI): Industrial setting with crates and debris
- Kamakura Beach: Open area with rocks and environmental obstacles
- City Streets: Urban environment with multiple levels and hiding spots

## Installation

### Prerequisites
- Python 3.7+
- pip
- Node.js 14+
- npm

### Setup
1. Navigate to the game directory
2. Install Python dependencies:
```bash
pip install -r requirements.txt
```
3. Install web server dependencies:
```bash
npm install
```

## Running the Game

### Native Python version
```bash
python main.py
```

### Web version (recommended for sharing)
```bash
npm start
```

Then open `http://localhost:3000` in your browser.

If you want others on your local network to join, open the server log and use the displayed network address, for example:
```bash
http://192.168.1.100:3000
```

## Controls

### Movement
- **W/A/S/D**: Move character

### Combat
- **Left Mouse Click**: Basic melee attack
- **Right Mouse Click**: Vector Snatch (grab/pull enemies)
- **E**: Activate/Deactivate Vibration Mode (DNA Voice)
- **Q**: Switch between combat forms (Lucy → Nyu → DNA Voice)
- **ESC**: Open/Close menu

### Menu
- **SPACE**: Start game
- **1**: Play as Lucy (Balanced)
- **2**: Play as Nyu (Evasive)
- **3**: Play as DNA Voice (Power)
- **ESC**: Quit

## Game Mechanics

### Style Meter
The style meter builds up by:
- Landing successive attacks
- Using diverse attack types (melee + vector grab + vibration)
- Maintaining combo chains

Your style rank determines:
- Damage multiplier
- Visual feedback
- Achievement bonuses

Ranks: D → C → B → A → S

### Vibration Mode
- Activates with E key
- Doubles damage for all attacks
- **Cost**: 2 HP per second
- **Duration**: 10 seconds maximum
- Drains faster if you keep moving with DNA Voice form

### Vector Snatch
- Pull single target towards you
- Can be used on enemies or objects
- Builds combo meter
- Good for positioning enemies

### Phasing Attack
Described in mechanics - hidden within vector attacks for internal damage.

### Combo System
- Each successful attack increases combo
- Combo decays after 5 seconds without attacks
- Combo multiplier increases damage
- Bonus points for high combos

## Game Progression

1. **Wave System**: Each wave spawns stronger enemies
2. **Five Waves**: Beat all waves to achieve victory
3. **Difficulty Scaling**: 
   - Wave 1: 4 SAT Soldiers
   - Wave 2: Mixed SAT + Nana
   - Wave 3+: Includes Mariko boss battles

## Tips & Strategies

1. **Switch Forms**: Use Lucy for balanced play, Nyu for dodging, DNA Voice for heavy damage
2. **Environmental Objects**: Grab nearby objects and hurl them at enemies for massive damage
3. **Style Builds**: Alternate between different attack types to maximize style meter
4. **Health Management**: Don't spam Vibration Mode - the health drain is real!
5. **Positioning**: Keep distance when your health is low
6. **Vector Snatch**: Great for pulling dangerous enemies away from other allies or luring them into environmental hazards

## Development

### Project Structure
```
elfen-lied/
├── main.py              # Entry point
├── requirements.txt     # Python dependencies
├── README.md           # This file
└── game/
    ├── __init__.py
    ├── constants.py     # Game settings and constants
    ├── player.py        # Player/Lucy character class
    ├── vector_system.py # Vector mechanics system
    ├── combat_system.py # Combat and style meter logic
    ├── enemy.py         # Enemy AI and types
    ├── level.py         # Level design and environments
    ├── ui.py            # Heads-up display and menus
    └── game_manager.py  # Main game controller
```

### Future Enhancements
- Particle effects for vector attacks
- Sound effects and music
- Improved enemy AI patterns
- More playable characters
- Power-ups and weapon drops
- Boss-specific attack patterns
- Level editing tools
- Combo finisher animations
- Multiplayer co-op support

## Known Issues & Limitations
- No collision detection between player and environmental objects
- Vector graphics are simplified shapes
- Limited AI behavior variation
- No pause menu implementation yet

## Credits
- Game Design: Based on Devil May Cry 5 combat system and Elfen Lied anime/manga
- Implementation: Python with Pygame

## License
Educational/Personal Use Only

---

**Enjoy the game and master the Art of Combat!**
