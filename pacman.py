import pygame
from constants import TILE_SIZE, YELLOW, BLACK
import math
from reflex_agent import ReflexAgent
from minimax_agent import MinimaxAgent
from alphabeta_agent import AlphaBetaAgent

class PacMan:
    def __init__(self, game_map):
        self.map = game_map
        self.score = 0

        # AI Mode: 'manual', 'reflex', 'minimax', 'alphabeta'
        self.ai_mode = 'manual'
        self.ai_update_counter = 0
        self.ai_update_frequency = 10  # Update AI decision every N frames

        # Initialize AI agents
        self.reflex_agent = ReflexAgent(game_map)
        self.minimax_agent = MinimaxAgent(game_map, depth=2)
        self.alphabeta_agent = AlphaBetaAgent(game_map, depth=3)

        # Sensing parameters
        self.sense_radius = 5  # Grid tiles radius for sensing ghosts

        # Animation state
        self.animation_index = 0
        self.animation_timer = 0
        self.animation_speed = 5  # Frames per sprite switch

        # Load Pac-Man sprites
        self.sprites = {}
        try:
            # Load sprite frames for animation
            sprite_files = {
                'right': ['pac_right.png', 'pac_right2.png'],
                'left': ['pac_left.png', 'pac_left2.png'],
                'up': ['pac_up.png', 'pac_up2.png'],
                'down': ['pac_down.png', 'pac_down2.png']
            }
            
            # Scale sprites to fit better with the tile size if needed
            sprite_scale = TILE_SIZE * 0.8  # Make sprite 80% of tile size
            
            for direction, files in sprite_files.items():
                self.sprites[direction] = []
                for file in files:
                    image = pygame.image.load(file).convert_alpha()
                    scaled_image = pygame.transform.scale(
                        image, 
                        (int(sprite_scale), int(sprite_scale))
                    )
                    self.sprites[direction].append(scaled_image)

        except pygame.error as e:
            print(f"Could not load sprites: {e}")
            # Fallback to None if sprites can't be loaded
            self.sprites = None
        
        # Starting position (grid coordinates)
        self.grid_x = 13
        self.grid_y = 17
        
        # Pixel position - ensure we start perfectly centered
        self.x = float(self.grid_x * TILE_SIZE + TILE_SIZE // 2)
        self.y = float(self.grid_y * TILE_SIZE + TILE_SIZE // 2)
        
        # Movement
        self.dx = 0
        self.dy = 0
        self.speed = 2
        
        # Direction buffer (for smooth direction changes)
        self.next_dx = 0
        self.next_dy = 0
        
        # Current facing direction for sprite selection
        self.facing_direction = 'right'  # Default facing direction
        
        self.radius = 8  # Keep for fallback rendering
    
    def set_direction(self, dx, dy):
        """Set the desired direction for Pac-Man"""
        self.next_dx = dx
        self.next_dy = dy

    def set_ai_mode(self, mode):
        """Set the AI mode for Pac-Man"""
        self.ai_mode = mode
        print(f"Pac-Man AI mode set to: {mode}")
    
    def sense_ghosts(self, ghosts):
        """
        Detect ghosts within sensing radius
        Returns list of (ghost, distance, direction_vector) tuples
        """
        sensed_ghosts = []
        
        for ghost in ghosts:
            # Calculate Manhattan distance
            dist = abs(self.grid_x - ghost.grid_x) + abs(self.grid_y - ghost.grid_y)
            
            if dist <= self.sense_radius:
                # Calculate direction vector
                dx = ghost.grid_x - self.grid_x
                dy = ghost.grid_y - self.grid_y
                
                sensed_ghosts.append({
                    'ghost': ghost,
                    'distance': dist,
                    'direction': (dx, dy),
                    'is_frightened': ghost.mode == 'frightened'
                })
        
        return sensed_ghosts
    
    def get_valid_moves(self):
        """Get list of valid directions Pac-Man can move"""
        valid_moves = []
        directions = [
            (0, -1, 'up'),
            (0, 1, 'down'),
            (-1, 0, 'left'),
            (1, 0, 'right')
        ]
        
        for dx, dy, name in directions:
            next_x = self.grid_x + dx
            next_y = self.grid_y
            
            # Handle wrapping
            check_x = next_x
            if next_x < 0:
                check_x = self.map.cols - 1
            elif next_x >= self.map.cols:
                check_x = 0
            
            if not self.map.is_wall(check_x, next_y):
                valid_moves.append((dx, dy, name))
        
        return valid_moves
    
    def update_ai(self, ghosts):
        """Update Pac-Man based on AI algorithm"""
        if self.ai_mode == 'manual':
            return  # Manual control via keyboard
        
        # Update AI decision periodically
        self.ai_update_counter += 1
        if self.ai_update_counter < self.ai_update_frequency:
            return
        
        self.ai_update_counter = 0
        
        # Only make decisions when centered on a tile
        if not self.is_centered_on_tile():
            return
        
        # Choose direction based on AI algorithm
        dx, dy = 0, 0
        
        if self.ai_mode == 'reflex':
            dx, dy = self.reflex_agent.get_action(self, ghosts)
        elif self.ai_mode == 'minimax':
            dx, dy = self.minimax_agent.get_action(self, ghosts)
        elif self.ai_mode == 'alphabeta':
            dx, dy = self.alphabeta_agent.get_action(self, ghosts)
        
        if dx != 0 or dy != 0:
            self.set_direction(dx, dy)
    
    def update_facing_direction(self):
        """Update the facing direction based on current movement"""
        if self.dx > 0:
            self.facing_direction = 'right'
        elif self.dx < 0:
            self.facing_direction = 'left'
        elif self.dy > 0:
            self.facing_direction = 'down'
        elif self.dy < 0:
            self.facing_direction = 'up'
    
    def is_centered_on_tile(self):
        """Check if Pac-Man is centered on a tile"""
        center_x = self.grid_x * TILE_SIZE + TILE_SIZE // 2
        center_y = self.grid_y * TILE_SIZE + TILE_SIZE // 2
        
        # Allow small tolerance for floating point precision
        tolerance = 1
        return (abs(self.x - center_x) <= tolerance and 
                abs(self.y - center_y) <= tolerance)
    
    def can_move_to_tile(self, grid_x, grid_y):
        """Check if Pac-Man can move to the specified grid position"""
        # Handle wrapping for checking walls
        check_x = grid_x
        if grid_x < 0:
            check_x = self.map.cols - 1
        elif grid_x >= self.map.cols:
            check_x = 0
            
        return not self.map.is_wall(check_x, grid_y)
    
    def update(self, ghosts=None):
        """Update Pac-Man's position"""
        # Update AI if enabled
        if ghosts is not None:
            self.update_ai(ghosts)

        # Only allow direction changes when centered on a tile
        if (self.next_dx != 0 or self.next_dy != 0) and self.is_centered_on_tile():
            # Calculate the next tile position for the new direction
            next_grid_x = self.grid_x + self.next_dx
            next_grid_y = self.grid_y + self.next_dy
            
            if self.can_move_to_tile(next_grid_x, next_grid_y):
                # Snap to perfect center before changing direction
                self.x = float(self.grid_x * TILE_SIZE + TILE_SIZE // 2)
                self.y = float(self.grid_y * TILE_SIZE + TILE_SIZE // 2)
                
                # Change direction
                self.dx = self.next_dx
                self.dy = self.next_dy
                self.next_dx = 0
                self.next_dy = 0
        
        # Move Pac-Man if possible
        if self.dx != 0 or self.dy != 0:
            # Calculate the next tile we're moving towards
            next_grid_x = self.grid_x + self.dx
            next_grid_y = self.grid_y + self.dy
            
            if self.can_move_to_tile(next_grid_x, next_grid_y):
                # Move towards the next tile
                self.x += self.dx * self.speed
                self.y += self.dy * self.speed
                
                # Check if we've reached the center of the next tile
                next_center_x = next_grid_x * TILE_SIZE + TILE_SIZE // 2
                next_center_y = next_grid_y * TILE_SIZE + TILE_SIZE // 2
                
                # If we've passed the center of the next tile, snap to it
                if ((self.dx > 0 and self.x >= next_center_x) or
                    (self.dx < 0 and self.x <= next_center_x) or
                    (self.dy > 0 and self.y >= next_center_y) or
                    (self.dy < 0 and self.y <= next_center_y)):
                    
                    self.x = float(next_center_x)
                    self.y = float(next_center_y)
                    self.grid_x = next_grid_x
                    self.grid_y = next_grid_y
                
                # Handle screen wrapping
                if self.grid_x < 0:
                    self.grid_x = self.map.cols - 1
                    # Smooth wrapping: appear from the right side
                    self.x = float(self.map.cols * TILE_SIZE + TILE_SIZE // 2)
                elif self.grid_x >= self.map.cols:
                    self.grid_x = 0
                    # Smooth wrapping: appear from the left side
                    self.x = float(-1 * TILE_SIZE + TILE_SIZE // 2)
            else:
                # Stop if can't move in current direction
                self.dx = 0
                self.dy = 0
        
        # Update animation
        if self.dx != 0 or self.dy != 0:
            self.animation_timer += 1
            if self.animation_timer >= self.animation_speed:
                self.animation_timer = 0
                self.animation_index = (self.animation_index + 1) % 2
        else:
            # Reset to open mouth when stopped
            self.animation_index = 0
        
        # Update facing direction based on movement
        self.update_facing_direction()
    
    def draw(self, screen):
        """Draw Pac-Man on the screen"""
        if self.sprites and self.facing_direction in self.sprites:
            # Draw the appropriate sprite frame
            frames = self.sprites[self.facing_direction]
            sprite = frames[self.animation_index % len(frames)]
            
            sprite_rect = sprite.get_rect()
            sprite_rect.center = (int(self.x), int(self.y))
            screen.blit(sprite, sprite_rect)
        else:
            # Fallback to yellow circle if sprites aren't available
            pygame.draw.circle(screen, YELLOW, (int(self.x), int(self.y)), self.radius)
            
            # Draw a small line to indicate direction
            if self.dx != 0 or self.dy != 0:
                end_x = self.x + self.dx * 10
                end_y = self.y + self.dy * 10
                pygame.draw.line(screen, BLACK, (int(self.x), int(self.y)), (int(end_x), int(end_y)), 2)
    
    def draw_sensing_area(self, screen, ghosts):
        """Draw Pac-Man's sensing area for debugging/visualization"""
        # Draw sensing radius circle
        center = (int(self.x), int(self.y))
        radius_pixels = self.sense_radius * TILE_SIZE
        
        # Draw translucent circle
        surface = pygame.Surface((radius_pixels * 2, radius_pixels * 2), pygame.SRCALPHA)
        pygame.draw.circle(surface, (255, 255, 0, 30), (radius_pixels, radius_pixels), radius_pixels)
        screen.blit(surface, (center[0] - radius_pixels, center[1] - radius_pixels))
        
        # Draw outline
        pygame.draw.circle(screen, (255, 255, 0, 100), center, radius_pixels, 2)
        
        # Highlight sensed ghosts
        sensed = self.sense_ghosts(ghosts)
        for ghost_info in sensed:
            ghost = ghost_info['ghost']
            ghost_pos = (int(ghost.x), int(ghost.y))
            
            # Draw line from Pac-Man to sensed ghost
            color = (0, 255, 0) if ghost_info['is_frightened'] else (255, 0, 0)
            pygame.draw.line(screen, color, center, ghost_pos, 2)