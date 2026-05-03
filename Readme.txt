PAC-MAN GAME

This is a Pac-Man game made with Pygame.
It includes:
- 4 ghosts with changeable pathfinding (DFS / BFS / A*)
- Pac-Man can be controlled manually or by AI (Reflex / Minimax / Alpha-Beta)
- Ghost modes: Scatter / Chase / Frightened (after power pellet)
- Debug visuals: ghost paths + Pac-Man sensing radius


Requirements
- Python 3.x
- pygame

Install:
pip install pygame

How to Run
From the project folder run:
python pacman_game.py


Controls
1) Manual Movement (ONLY when Pac-Man mode = Manual)
- Arrow Up    = move up
- Arrow Down  = move down
- Arrow Left  = move left
- Arrow Right = move right

2) Debug Toggles (work in any mode)
- P = toggle ghost path visualization (shows ghost paths)
- S = toggle Pac-Man sensing visualization (shows sensing radius + lines to ghosts)
- R = restart (ONLY when Game Over)

3) Mouse UI Panel (right side)
You can click buttons to switch AI during gameplay:

Ghost AI (per ghost):
- DFS
- BFS
- A*

Pac-Man AI:
- Manual
- Reflex
- Minimax
- Alpha-Beta


How the Game Works (Basic)
Game Loop:
- Handle input (keyboard/mouse)
- Update Pac-Man
- Update ghost modes (Scatter/Chase/Frightened)
- Update ghosts movement/pathing
- Check collisions
- Check food collection
- Draw everything
- Limit FPS

Collisions:
- If Pac-Man touches a ghost and the ghost is NOT frightened -> GAME OVER
- If Pac-Man touches a frightened ghost -> Pac-Man eats it (+20) and ghost respawns

Win Condition:
- If score >= 252 -> You Win (game ends)

Scoring
- Dot          = +1
- Power pellet = +5 (also triggers frightened mode)
- Cherry       = +10
- Eat ghost (frightened) = +20

Ghost System
There are 4 ghosts:
- Red ghost    (starts with DFS)
- Pink ghost   (starts with BFS)
- Blue ghost   (starts with A*)
- Yellow ghost (starts with BFS)

Ghost Modes:
A timer schedule switches all ghosts between Scatter and Chase.

Schedule (seconds):
1) Scatter 2
2) Chase 20
3) Scatter 7
4) Chase 20
5) Scatter 5
6) Chase 20
7) Scatter 5
8) Chase forever

Frightened Mode:
- Trigger: Pac-Man eats a power pellet
- Duration: ~10 seconds
- During frightened: ghosts are edible
- If eaten: ghost is reset to the ghost-house area (around grid 13,14)
  and returns to the current scheduled mode

Ghost Pathfinding Algorithms:
- DFS: explores deep paths first (not always shortest)
- BFS: shortest path in a grid (often very direct)
- A*: shortest path using a heuristic (usually efficient)

You can change ghost pathfinding anytime from the UI panel.

Pac-Man Modes:
1) Manual
- Player controls with arrow keys (only in this mode)
2) Reflex Agent
- Chooses the best immediate move only (no planning)
- Heuristic considers food distance, ghost danger, frightened ghosts, food on tile
3) Minimax Agent (depth = 2)
- Looks ahead a few steps
- Pac-Man = maximizing player, ghosts = minimizing player
4) Alpha-Beta Agent (depth = 3)
- Like minimax but faster (prunes branches)
- Can search deeper due to pruning

AI Timing:
- AI decisions update every 10 frames
- Pac-Man only changes direction when centered on a tile (smooth turns)

Pac-Man Sensing (Debug)
- Sensing radius = 5 tiles (Manhattan distance)
When sensing display is ON (press S):
- A circle shows Pac-Man’s sensing radius
- Lines point to ghosts inside the radius:
  - Green line = frightened ghost
  - Red line   = dangerous ghost

Cherry Bonus
- Spawns when dots eaten hits:
  - 70 dots
  - 170 dots
- Position: grid (14,17)
- Duration: ~8 seconds
- Value: +10