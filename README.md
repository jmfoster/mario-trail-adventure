# Mario Trail Adventure

A Mario-themed Oregon Trail game built with Pygame! Journey to the Mushroom Kingdom with Mario, Luigi, Princess Peach, and Captain Toad while facing disasters, hunting for food, and managing supplies.

## Features

### Characters
- **Mario** (Health: 100, Skill: 70%)
- **Luigi** (Health: 100, Skill: 60%)
- **Princess Peach** (Health: 100, Skill: 50%)
- **Captain Toad** (Health: 100, Skill: 80%)

### Steeds
- **Bull Rush**: Fast and strong but expensive ($500)
- **Yoshi**: Slower but cheaper ($200)

### Wagons
- **Mini Wagon**: Fast and light but small capacity
- **Mega Wagon**: Big capacity but slower and heavier

### Gameplay
- **Resource Management**: Food depletes daily, buy supplies in towns
- **Hunting System**: Hunt wandering Goombas with Fire Flower for food
- **Skill-Based Disasters**: Each character's skill determines disaster survival chance
- **Journey Progress**: Reach 3 towns to win at the Mushroom Kingdom

### Secret Features
Discover hidden content by pressing arrow keys in different screens:
- **Secret Characters**: Powerful allies with high stats
- **Secret Steed**: Superior speed, strength, and efficiency
- **Secret Wagon**: Ultimate capacity and speed combination
- **Secret Weapon**: Infinite ammunition for endless hunting

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the game:
```bash
python3 mario_trail_game.py
```

## Controls

- **Arrow Keys**: Navigate menus and discover secrets
- **Number Keys**: Select options in menus
- **F**: Buy food
- **A**: Buy ammunition
- **H**: Hunt for food (when on trail)
- **Mouse**: Click to shoot Goombas while hunting
- **SPACE**: Progress through game/continue trail
- **ESC**: Return from hunting to trail
- **R**: Restart after game over
- **Q**: Quit game

## Game Strategy

1. **Character Skills Matter**: Captain Toad has the highest survival rate (80%), Princess Peach the lowest (50%)
2. **Supply Management**: Stock up on food and ammunition in towns
3. **Hunting Precision**: You must hit Goombas directly to get food - missing wastes ammo
4. **Distance Goal**: Travel 3,000 miles and reach 3 towns to win

## Technical Details

- Built with Pygame 2.5.2
- Detailed character portraits with unique features
- Real-time Goomba spawning and movement
- Skill-based disaster survival system
- Multiple secret unlock mechanisms

Enjoy your journey to the Mushroom Kingdom! 🍄