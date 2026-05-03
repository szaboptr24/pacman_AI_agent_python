import pygame
import random
from collections import deque
import heapq
from constants import TILE_SIZE, RED

class Ghost:
    def __init__(self, game_map, color, start_x, start_y, search_alg='bfs'):
        self.map = game_map
        self.color = color
        self.search_alg = search_alg  # 'dfs', 'bfs', or 'astar'
        
        # Load ghost sprites for all directions
        self.sprites = {}
        self.frightened_sprite = None
        try:
            self.sprites['right'] = pygame.image.load(f'ghost_{color}_right.png').convert_alpha()
            self.sprites['left'] = pygame.image.load(f'ghost_{color}_left.png').convert_alpha()
            self.sprites['up'] = pygame.image.load(f'ghost_{color}_up.png').convert_alpha()
            self.sprites['down'] = pygame.image.load(f'ghost_{color}_down.png').convert_alpha()
            
            # Load frightened sprite
            frightened_img = pygame.image.load('frightened.png').convert_alpha()
            
            # Scale sprites to fit better with the tile size
            sprite_scale = TILE_SIZE * 0.8  # Make sprite 80% of tile size
            for direction in self.sprites:
                self.sprites[direction] = pygame.transform.scale(
                    self.sprites[direction], 
                    (int(sprite_scale), int(sprite_scale))
                )
            
            self.frightened_sprite = pygame.transform.scale(
                frightened_img,
                (int(sprite_scale), int(sprite_scale))
            )
                
        except pygame.error as e:
            print(f"Could not load ghost sprites: {e}")
            self.sprites = None
        
        # Starting position (grid coordinates)
        self.grid_x = start_x
        self.grid_y = start_y
        self.start_x = start_x
        self.start_y = start_y
        
        # Pixel position - ensure we start perfectly centered
        self.x = float(self.grid_x * TILE_SIZE + TILE_SIZE // 2)
        self.y = float(self.grid_y * TILE_SIZE + TILE_SIZE // 2)
        
        # Movement
        self.dx = 0
        self.dy = 0
        self.normal_speed = 1
        self.frightened_speed = 0.5
        self.speed = self.normal_speed
        
        # Current facing direction for sprite selection
        self.facing_direction = 'right'
        
        # AI state
        self.mode = 'chase'  # chase, scatter, frightened
        self.previous_mode = 'chase'
        self.frightened_timer = 0
        
        self.radius = 8  # Keep for fallback rendering

        # Pathfinding state
        self.pacman_last_pos = None
        self.path = []
        self.path_index = 0
    
    def manhattan_distance(self, pos1, pos2):
        """Calculate Manhattan distance between two positions"""
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])
    
    def get_neighbors(self, pos):
        """Get valid neighboring positions"""
        x, y = pos
        neighbors = []
        directions = [(0, -1), (0, 1), (-1, 0), (1, 0)]  # up, down, left, right
        
        for dx, dy in directions:
            next_x, next_y = x + dx, y + dy
            if not self.map.is_wall(next_x, next_y):
                neighbors.append((next_x, next_y))
        
        return neighbors
    
    def dfs_pathfind(self, start, goal):
        """Depth-First Search pathfinding"""
        if start == goal:
            return []
        
        stack = [(start, [start])]
        visited = set()
        
        while stack:
            current, path = stack.pop()
            
            if current in visited:
                continue
            
            visited.add(current)
            
            if current == goal:
                return path[1:]  # Return path without start position
            
            for neighbor in self.get_neighbors(current):
                if neighbor not in visited:
                    stack.append((neighbor, path + [neighbor]))
        
        return []  # No path found
    
    def bfs_pathfind(self, start, goal):
        """Breadth-First Search pathfinding"""
        if start == goal:
            return []
        
        queue = deque([(start, [start])])
        visited = set([start])
        
        while queue:
            current, path = queue.popleft()
            
            for neighbor in self.get_neighbors(current):
                if neighbor == goal:
                    return path[1:] + [neighbor]  # Return path without start position
                
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))
        
        return []  # No path found
    
    def astar_pathfind(self, start, goal):
        """A* pathfinding with Manhattan heuristic"""
        if start == goal:
            return []
        
        open_set = [(0, start, [start])]  # (f_score, position, path)
        g_scores = {start: 0}
        visited = set()
        
        while open_set:
            f_score, current, path = heapq.heappop(open_set)
            
            if current in visited:
                continue
            
            visited.add(current)
            
            if current == goal:
                return path[1:]  # Return path without start position
            
            current_g = g_scores[current]
            
            for neighbor in self.get_neighbors(current):
                if neighbor in visited:
                    continue
                
                tentative_g = current_g + 1
                
                if neighbor not in g_scores or tentative_g < g_scores[neighbor]:
                    g_scores[neighbor] = tentative_g
                    h_score = self.manhattan_distance(neighbor, goal)
                    f_score = tentative_g + h_score
                    
                    heapq.heappush(open_set, (f_score, neighbor, path + [neighbor]))
        
        return []  # No path found
    
    def find_path_to_target(self, target_pos):
        """Find path to target using the selected search algorithm"""
        start_pos = (self.grid_x, self.grid_y)
        
        if self.search_alg == 'dfs':
            return self.dfs_pathfind(start_pos, target_pos)
        elif self.search_alg == 'bfs':
            return self.bfs_pathfind(start_pos, target_pos)
        elif self.search_alg == 'astar':
            return self.astar_pathfind(start_pos, target_pos)
        else:
            return self.bfs_pathfind(start_pos, target_pos)  # Default to BFS
    
    def get_valid_moves(self):
        """Get list of valid directions the ghost can move"""
        valid_moves = []
        directions = [
            (0, -1, 'up'),
            (0, 1, 'down'), 
            (-1, 0, 'left'),
            (1, 0, 'right')
        ]
        
        for dx, dy, direction in directions:
            next_x = self.grid_x + dx
            next_y = self.grid_y + dy
            if not self.map.is_wall(next_x, next_y):
                valid_moves.append((dx, dy, direction))
        
        return valid_moves
    
    def choose_direction(self, pacman):
        """AI logic to choose ghost direction using pathfinding algorithms"""
        valid_moves = self.get_valid_moves()
        
        if not valid_moves:
            return
        
        if self.mode == 'chase':
            # Use pathfinding to chase Pac-Man
            target_pos = (pacman.grid_x, pacman.grid_y)
            path = self.find_path_to_target(target_pos)
            
            if path and len(path) > 0:
                next_pos = path[0]
                dx = next_pos[0] - self.grid_x
                dy = next_pos[1] - self.grid_y
                
                # Determine facing direction
                if dx > 0:
                    self.facing_direction = 'right'
                elif dx < 0:
                    self.facing_direction = 'left'
                elif dy > 0:
                    self.facing_direction = 'down'
                elif dy < 0:
                    self.facing_direction = 'up'
                
                self.dx = dx
                self.dy = dy
            else:
                # Fallback to random movement if no path found
                move = random.choice(valid_moves)
                self.dx, self.dy, self.facing_direction = move
        
        elif self.mode == 'scatter':
            pass
        
        elif self.mode == 'frightened':
            pass
    
    def is_centered_on_tile(self):
        """Check if ghost is centered on a tile"""
        center_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
        center_y = self.grid_y * TILE_SIZE + TILE_SIZE // 2
        
        # Use small tolerance to avoid multiple triggers per tile
        # Speed is 0.5 or 1.0, so we will hit the center or be within 0.5
        tolerance = 0.1
        return (abs(self.x - center_x) <= tolerance and 
                abs(self.y - center_y) <= tolerance)
    
    def get_scatter_target(self):
        """Get the scatter target corner based on ghost color"""
        rows = len(self.map.layout)
        cols = len(self.map.layout[0])
        
        if self.color == 'red':
            return (cols - 2, 1)  # Top Right
        elif self.color == 'pink':
            return (1, 1)  # Top Left
        elif self.color == 'blue':
            return (cols - 2, rows - 2)  # Bottom Right
        elif self.color == 'yellow':
            return (1, rows - 2)  # Bottom Left
        else:
            return (1, 1) # Default

    def set_mode(self, mode):
        """Set the ghost mode"""
        if self.mode == mode:
            return
            
        self.mode = mode
        if mode == 'frightened':
            self.speed = self.frightened_speed
            self.path = [] # Clear path to force immediate reaction
        else:
            self.speed = self.normal_speed
            self.path = [] # Recalculate path for new target

    def get_frightened_move(self, pacman):
        """Calculate move for frightened state (avoid Pac-Man)"""
        valid_moves = self.get_valid_moves()
        if not valid_moves:
            return None
            
        # Filter moves that don't reverse direction immediately if possible?
        # For simplicity, just pick the one that maximizes distance to Pac-Man
        
        best_move = None
        max_dist = -1
        
        pacman_pos = (pacman.grid_x, pacman.grid_y)
        
        # Shuffle to add randomness when distances are equal
        random.shuffle(valid_moves)
        
        for dx, dy, direction in valid_moves:
            next_x = self.grid_x + dx
            next_y = self.grid_y + dy
            
            dist = self.manhattan_distance((next_x, next_y), pacman_pos)
            
            if dist > max_dist:
                max_dist = dist
                best_move = (dx, dy, direction)
                
        return best_move

    def get_chase_target(self, pacman, blinky=None):
        """Calculate chase target based on ghost personality"""
        if self.color == 'red':  # Blinky
            # Blinky targets Pac-Man directly
            return (pacman.grid_x, pacman.grid_y)
            
        elif self.color == 'pink':  # Pinky
            # Pinky targets Pac-Man from in front of him (4 tiles)
            dx, dy = pacman.dx, pacman.dy
            
            # If Pac-Man is not moving, use facing direction
            if dx == 0 and dy == 0:
                if pacman.facing_direction == 'left': dx = -1
                elif pacman.facing_direction == 'right': dx = 1
                elif pacman.facing_direction == 'up': dy = -1
                elif pacman.facing_direction == 'down': dy = 1
            
            target_x = pacman.grid_x + (dx * 4)
            target_y = pacman.grid_y + (dy * 4)
            return (target_x, target_y)
            
        elif self.color == 'blue':  # Inky
            # Inky targets Pac-Man directly
            return (pacman.grid_x, pacman.grid_y)
            
        elif self.color == 'yellow':  # Clyde
            # Clyde targets Pac-Man directly but only when it is 8 squares near Pac-Man
            dist = self.manhattan_distance((self.grid_x, self.grid_y), (pacman.grid_x, pacman.grid_y))
            
            if dist <= 8:
                return (pacman.grid_x, pacman.grid_y)
            else:
                # If far, scatter to corner
                return self.get_scatter_target()
                
        return (pacman.grid_x, pacman.grid_y)

    def get_closest_valid_position(self, target_pos):
        """Find the closest valid grid position to the target"""
        target_x, target_y = target_pos
        
        # Ensure integer coordinates
        target_x = int(target_x)
        target_y = int(target_y)
        
        # Clamp to map bounds
        rows = len(self.map.layout)
        cols = len(self.map.layout[0])
        
        # Clamp to be within the grid
        target_x = max(0, min(target_x, cols - 1))
        target_y = max(0, min(target_y, rows - 1))
        
        # If it's not a wall, return it
        if not self.map.is_wall(target_x, target_y):
            return (target_x, target_y)
            
        # If it is a wall, BFS to find closest non-wall
        queue = deque([(target_x, target_y)])
        visited = set([(target_x, target_y)])
        
        while queue:
            cx, cy = queue.popleft()
            
            if not self.map.is_wall(cx, cy):
                return (cx, cy)
            
            # Check neighbors
            directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
            for dx, dy in directions:
                nx, ny = cx + dx, cy + dy
                # Ensure we stay within bounds
                if 0 <= nx < cols and 0 <= ny < rows and (nx, ny) not in visited:
                    visited.add((nx, ny))
                    queue.append((nx, ny))
        
        # Fallback
        return (self.grid_x, self.grid_y)

    def update(self, pacman, blinky=None):
        """Update ghost position and recompute path every step"""
        
        # Handle Frightened Mode Movement
        if self.mode == 'frightened':
            # If we are centered on a tile, choose a new direction
            if self.is_centered_on_tile():
                move = self.get_frightened_move(pacman)
                if move:
                    self.dx, self.dy, self.facing_direction = move
            
            # Apply movement
            new_x = self.x + self.dx * self.speed
            new_y = self.y + self.dy * self.speed
            
            # Check wall collisions for pixel movement
            # Check if we crossed into a new tile
            next_grid_x = int((new_x) // TILE_SIZE)
            next_grid_y = int((new_y) // TILE_SIZE)
            
            if not self.map.is_wall(next_grid_x, next_grid_y):
                self.x = new_x
                self.y = new_y
                
                # Update grid coordinates if changed
                center_x = int(self.x // TILE_SIZE)
                center_y = int(self.y // TILE_SIZE)
                if center_x != self.grid_x or center_y != self.grid_y:
                    self.grid_x = center_x
                    self.grid_y = center_y
            else:
                # Snap to center if hitting wall (shouldn't happen with valid moves)
                self.x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
                self.y = self.grid_y * TILE_SIZE + TILE_SIZE // 2
                
            return

        # Handle Chase/Scatter Mode
        target_pos = None
        if self.mode == 'chase':
            raw_target = self.get_chase_target(pacman, blinky)
            target_pos = self.get_closest_valid_position(raw_target)
        elif self.mode == 'scatter':
            raw_target = self.get_scatter_target()
            target_pos = self.get_closest_valid_position(raw_target)
        
        current_ghost_pos = (self.grid_x, self.grid_y)
        
        # Recompute path when target moves (for chase) or if no path exists
        # For scatter, target is constant, so we only compute if path is empty
        should_recompute = False
        if self.mode == 'chase':
            if self.pacman_last_pos != target_pos or not self.path:
                should_recompute = True
        else: # scatter
            if not self.path:
                should_recompute = True
                
        if should_recompute:
            self.pacman_last_pos = target_pos
            
            # Use the correct pathfinding method calls with start and goal positions
            if self.search_alg == 'dfs':
                self.path = self.dfs_pathfind(current_ghost_pos, target_pos)
            elif self.search_alg == 'bfs':
                self.path = self.bfs_pathfind(current_ghost_pos, target_pos)
            elif self.search_alg == 'astar':
                self.path = self.astar_pathfind(current_ghost_pos, target_pos)
            
            # Reset path index when new path is computed
            self.path_index = 0
        
        # Move ghost along the computed path
        if self.path and len(self.path) > 0:
            if self.path_index < len(self.path):
                next_pos = self.path[self.path_index]
                
                # Calculate direction for sprite facing
                dx = next_pos[0] - self.grid_x
                dy = next_pos[1] - self.grid_y
                
                # Update facing direction
                if dx > 0:
                    self.facing_direction = 'right'
                elif dx < 0:
                    self.facing_direction = 'left'
                elif dy > 0:
                    self.facing_direction = 'down'
                elif dy < 0:
                    self.facing_direction = 'up'
                
                # Update current movement vector
                self.dx = dx
                self.dy = dy
                
                # Calculate target pixel position
                target_x = next_pos[0] * TILE_SIZE + TILE_SIZE // 2
                target_y = next_pos[1] * TILE_SIZE + TILE_SIZE // 2
                
                # Move towards target position
                if abs(self.x - target_x) > self.speed:
                    self.x += self.speed if target_x > self.x else -self.speed
                else:
                    self.x = target_x
                
                if abs(self.y - target_y) > self.speed:
                    self.y += self.speed if target_y > self.y else -self.speed
                else:
                    self.y = target_y
                
                # If we've reached the target position, update grid position and advance path
                if self.x == target_x and self.y == target_y:
                    self.grid_x, self.grid_y = next_pos
                    self.path_index += 1
        else:
            # Fallback if no path found (e.g. stuck or target unreachable)
            # Just stay put or random move?
            pass

    def draw(self, screen):
        """Draw ghost on the screen"""
        if self.mode == 'frightened' and self.frightened_sprite:
             # Draw frightened sprite
             sprite_rect = self.frightened_sprite.get_rect()
             sprite_rect.center = (int(self.x), int(self.y))
             screen.blit(self.frightened_sprite, sprite_rect)
        elif self.sprites and self.facing_direction in self.sprites:
            # Draw the appropriate sprite
            sprite = self.sprites[self.facing_direction]
            sprite_rect = sprite.get_rect()
            sprite_rect.center = (int(self.x), int(self.y))
            screen.blit(sprite, sprite_rect)
        else:
            # Fallback to colored circle if sprites aren't available
            color_map = {
                'red': (255, 0, 0),
                'pink': (255, 184, 255),
                'blue': (0, 255, 255),
                'yellow': (255, 255, 0)
            }
            # If frightened but no sprite, use blue
            if self.mode == 'frightened':
                ghost_color = (0, 0, 255) # Dark Blue
            else:
                ghost_color = color_map.get(self.color, RED)
            
            pygame.draw.circle(screen, ghost_color, (int(self.x), int(self.y)), self.radius)
    
    def get_position(self):
        """Get current grid position"""
        return (self.grid_x, self.grid_y)
    
    def collides_with(self, other_object):
        """Check collision with another object (like Pac-Man)"""
        distance = ((self.x - other_object.x) ** 2 + (self.y - other_object.y) ** 2) ** 0.5
        return distance < (self.radius + other_object.radius)