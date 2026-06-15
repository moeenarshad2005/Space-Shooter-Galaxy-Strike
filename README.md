# Space Shooter - Galaxy Strike

Space Shooter is a 2D arcade-style space shooting game built entirely in Python using the Pygame library. You control a spaceship and fight through 5 levels of increasingly difficult enemies, ending each level with a boss fight.


## How to Play

Move your ship using WASD or the arrow keys. Hold Space to shoot. Press B to use a bomb which clears all bullets and damages all enemies on screen. Survive all 5 levels and defeat every boss to win.


## Features

The game has 5 levels with a boss at the end of each one. Your ship visually upgrades at the start of every new level, changing colour and gaining extra weapons. There are three types of enemies: fighter ships that fly in formation, heavy ships that fire spread shots, and tracking enemies that aim directly at the player. Bosses move across the screen and fire in multiple attack patterns that get more aggressive as their health drops.

Asteroids appear throughout every level and can be destroyed by shooting them. Power-ups drop randomly from defeated enemies and bosses. The available power-ups are a health pickup that restores one life, a rapid fire pickup that increases your fire rate for a few seconds, a shield that absorbs three hits, a bomb pickup that gives you an extra screen-clearing bomb, and a spread shot that fires three bullets at once.

The main menu shows a level map where completed levels are unlocked. You can start a new game from level 1 or continue from your last unlocked level. High scores are saved during your session.


## Requirements

Python 3 and Pygame are required to run this game.

Install Pygame by running:

```
pip install pygame
```


## How to Run

```
python space_shooter.py
```


## Controls

- WASD or Arrow Keys to move
- Space to shoot, hold it down for rapid fire
- B to use a bomb


## File Structure

The entire game is contained in a single file called space_shooter.py. It includes all game logic, drawing functions, enemy behaviour, level builder, power-up system, boss fights, screen managers, and the main game loop.
