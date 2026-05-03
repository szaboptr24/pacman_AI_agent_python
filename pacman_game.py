import pygame
import sys
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, BLACK, TILE_SIZE
from game_map import Map
from pacman import PacMan
from ghost import Ghost

# Initialize Pygame
pygame.init()

class Button:
    def __init__(self, x, y, width, height, text, font_size=16):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = pygame.font.Font(None, font_size)
        self.is_selected = False
        self.color = (70, 70, 70)
        self.selected_color = (100, 150, 100)
        self.text_color = (255, 255, 255)
        
    def draw(self, screen):
        color = self.selected_color if self.is_selected else self.color
        pygame.draw.rect(screen, color, self.rect)
        pygame.draw.rect(screen, (255, 255, 255), self.rect, 2)
        
        text_surface = self.font.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)
        
    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

class PacManGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Pac-Man Game")
        self.clock = pygame.time.Clock()
        
        # Initialize map
        self.map = Map()
        
        # Initialize Pac-Man
        self.pacman = PacMan(self.map)
        
        # Initialize 4 ghosts in corners with different search algorithms
        # Top-left area (red ghost) - uses DFS
        self.red_ghost = Ghost(self.map, 'red', 1, 1, 'dfs')
        
        # Top-right area (pink ghost) - uses BFS  
        self.pink_ghost = Ghost(self.map, 'pink', 26, 1, 'bfs')
        
        # Bottom-left area (blue ghost) - uses A*
        self.blue_ghost = Ghost(self.map, 'blue', 1, 26, 'astar')
        
        # Bottom-right area (yellow ghost) - uses BFS (default)
        self.yellow_ghost = Ghost(self.map, 'yellow', 26, 1, 'bfs')
        
        # Store all ghosts in a list for easier management
        self.ghosts = [self.red_ghost, self.pink_ghost, self.blue_ghost, self.yellow_ghost]
        
        # Ghost AI State Management
        # Schedule: (duration_in_seconds, mode)
        self.scatter_chase_schedule = [
            (2, 'scatter'),
            (20, 'chase'),
            (7, 'scatter'),
            (20, 'chase'),
            (5, 'scatter'),
            (20, 'chase'),
            (5, 'scatter'),
            (-1, 'chase') # -1 means infinite
        ]
        self.schedule_index = 0
        self.mode_timer = 0
        self.frightened_duration = 10 * FPS # 10 seconds
        self.frightened_timer = 0
        self.current_mode = 'scatter' # Start with scatter
        
        # Apply initial mode
        self.apply_mode(self.current_mode)
        
        # Initialize UI controls
        self.init_ui_controls()
        
        # Path visualization toggle
        self.show_paths = False
        
        # Sensing visualization toggle
        self.show_sensing = False
        
        self.running = True
        self.game_over = False
        self.score = 0
        
        # Bonus Item (Cherry) State
        self.dots_eaten = 0
        self.cherry_active = False
        self.cherry_timer = 0
        self.cherry_duration = 8 * FPS  # 8 seconds
        self.cherry_pos = (14, 17)  # Position beneath ghost house
        
        # Load cherry image
        try:
            self.cherry_img = pygame.image.load('cherry.png').convert_alpha()
            self.cherry_img = pygame.transform.scale(self.cherry_img, (TILE_SIZE, TILE_SIZE))
        except pygame.error:
            self.cherry_img = None
    
    def init_ui_controls(self):
        """Initialize UI buttons for ghost algorithm selection"""
        # Calculate position based on map size to avoid empty space
        map_width = self.map.cols * TILE_SIZE
        panel_width = SCREEN_WIDTH - map_width
        
        button_width = 50
        button_height = 25
        button_spacing = 5
        
        # Center buttons in the panel
        total_buttons_width = (button_width * 3) + (button_spacing * 2)
        start_x = map_width + (panel_width - total_buttons_width) // 2
        
        # Ghost control buttons
        self.ghost_buttons = {}
        algorithms = ['DFS', 'BFS', 'A*']
        ghost_colors = ['red', 'pink', 'blue', 'yellow']
        
        for i, ghost_color in enumerate(ghost_colors):
            y_offset = 50 + i * 100
            self.ghost_buttons[ghost_color] = []
            
            for j, alg in enumerate(algorithms):
                button_x = start_x + j * (button_width + button_spacing)
                button_y = y_offset + 25
                
                button = Button(button_x, button_y, button_width, button_height, alg, 14)
                
                # Set initial selection based on ghost's current algorithm
                ghost = self.ghosts[i]
                if ((alg == 'DFS' and ghost.search_alg == 'dfs') or
                    (alg == 'BFS' and ghost.search_alg == 'bfs') or
                    (alg == 'A*' and ghost.search_alg == 'astar')):
                    button.is_selected = True
                
                self.ghost_buttons[ghost_color].append(button)
        
        # Pac-Man AI control buttons
        self.pacman_buttons = []
        pacman_algorithms = ['Manual', 'Reflex', 'Minimax', 'Alpha-Beta']
        
        pacman_y_offset = 470
        
        for i, alg in enumerate(pacman_algorithms):
            button_x = start_x + (i % 2) * (button_width + button_spacing)
            button_y = pacman_y_offset + (i // 2) * (button_height + button_spacing)
            
            button = Button(button_x, button_y, button_width, button_height, alg, 12)
            
            # Select Manual by default
            if alg == 'Manual':
                button.is_selected = True
            
            self.pacman_buttons.append(button)
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                # Manual controls only work when in manual mode
                if self.pacman.ai_mode == 'manual':
                    if event.key == pygame.K_UP:
                        self.pacman.set_direction(0, -1)
                    elif event.key == pygame.K_DOWN:
                        self.pacman.set_direction(0, 1)
                    elif event.key == pygame.K_LEFT:
                        self.pacman.set_direction(-1, 0)
                    elif event.key == pygame.K_RIGHT:
                        self.pacman.set_direction(1, 0)
                
                if event.key == pygame.K_p:
                    # Toggle path visualization
                    self.show_paths = not self.show_paths
                    status = "enabled" if self.show_paths else "disabled"
                    print(f"Path visualization {status}")
                elif event.key == pygame.K_s:
                    # Toggle sensing visualization
                    self.show_sensing = not self.show_sensing
                    status = "enabled" if self.show_sensing else "disabled"
                    print(f"Sensing visualization {status}")
                elif event.key == pygame.K_r and self.game_over:
                    # Restart game
                    self.__init__()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left mouse button
                    self.handle_button_click(event.pos)
    
    def handle_button_click(self, pos):
        """Handle clicks on algorithm selection buttons"""
        ghost_colors = ['red', 'pink', 'blue', 'yellow']
        algorithms = ['dfs', 'bfs', 'astar']
        
        # Handle ghost buttons
        for i, ghost_color in enumerate(ghost_colors):
            for j, button in enumerate(self.ghost_buttons[ghost_color]):
                if button.is_clicked(pos):
                    # Deselect all buttons for this ghost
                    for btn in self.ghost_buttons[ghost_color]:
                        btn.is_selected = False
                    
                    # Select clicked button
                    button.is_selected = True
                    
                    # Update ghost's search algorithm
                    self.ghosts[i].search_alg = algorithms[j]
                    print(f"Changed {ghost_color} ghost to {algorithms[j].upper()}")
                    break
        
        # Handle Pac-Man AI buttons
        pacman_ai_modes = ['manual', 'reflex', 'minimax', 'alphabeta']
        
        for i, button in enumerate(self.pacman_buttons):
            if button.is_clicked(pos):
                # Deselect all Pac-Man buttons
                for btn in self.pacman_buttons:
                    btn.is_selected = False
                
                # Select clicked button
                button.is_selected = True
                
                # Update Pac-Man's AI mode
                self.pacman.set_ai_mode(pacman_ai_modes[i])
                break
    
    def apply_mode(self, mode):
        """Apply a mode to all ghosts"""
        self.current_mode = mode
        print(f"Switching to {mode.upper()} mode")
        for ghost in self.ghosts:
            ghost.set_mode(mode)

    def update_ghost_modes(self):
        """Update ghost modes based on timer and schedule"""
        # If in frightened mode, handle that timer
        if self.current_mode == 'frightened':
            self.frightened_timer += 1
            if self.frightened_timer >= self.frightened_duration:
                self.frightened_timer = 0
                # Resume the schedule mode
                current_schedule_mode = self.scatter_chase_schedule[self.schedule_index][1]
                self.apply_mode(current_schedule_mode)
            return

        # Handle Scatter/Chase schedule
        if self.schedule_index < len(self.scatter_chase_schedule):
            duration, mode = self.scatter_chase_schedule[self.schedule_index]
            
            # If duration is -1, we stay in this mode forever
            if duration == -1:
                if self.current_mode != mode:
                    self.apply_mode(mode)
                return
            
            # Convert seconds to frames
            duration_frames = duration * FPS
            
            self.mode_timer += 1
            if self.mode_timer >= duration_frames:
                self.mode_timer = 0
                self.schedule_index += 1
                
                if self.schedule_index < len(self.scatter_chase_schedule):
                    new_mode = self.scatter_chase_schedule[self.schedule_index][1]
                    self.apply_mode(new_mode)

    def check_collisions(self):
        """Check for collisions between Pac-Man and ghosts"""
        for ghost in self.ghosts:
            if ghost.collides_with(self.pacman):
                if ghost.mode == 'frightened':
                    # Eat ghost
                    self.score += 20
                    print(f"Ate {ghost.color} ghost! Score: {self.score}")
                    
                    # Respawn in ghost house
                    # Center of the ghost house is roughly (13, 14)
                    ghost.grid_x = 13
                    ghost.grid_y = 14
                    ghost.x = ghost.grid_x * TILE_SIZE + TILE_SIZE // 2
                    ghost.y = ghost.grid_y * TILE_SIZE + TILE_SIZE // 2
                    ghost.path = []
                    
                    # Respawn in the current schedule mode (not frightened)
                    current_schedule_mode = self.scatter_chase_schedule[self.schedule_index][1]
                    ghost.set_mode(current_schedule_mode)
                else:
                    self.game_over = True
                    print(f"Game Over! Collision with {ghost.color} ghost!")
                    break
    
    def check_food_collection(self):
        """Check if Pac-Man collected any food"""
        food_type = self.map.check_for_food(self.pacman.grid_x, self.pacman.grid_y)
        if food_type == 'dot':
            self.score += 1
            self.dots_eaten += 1
            # Check for cherry spawn
            if self.dots_eaten == 70 or self.dots_eaten == 170:
                print("spawning cherry")
                self.spawn_cherry()
            # print("Dot collected! Score:", self.score)
        elif food_type == 'power_pellet':
            self.score += 5
            print("Power pellet collected! Score:", self.score)
            # Trigger frightened mode
            self.apply_mode('frightened')
            self.frightened_timer = 0
            
        # Check for cherry collection
        if self.cherry_active and self.pacman.grid_x == self.cherry_pos[0] and self.pacman.grid_y == self.cherry_pos[1]:
            self.score += 10
            self.cherry_active = False
            print("Cherry eaten! Score:", self.score)
            
    def spawn_cherry(self):
        """Spawn the bonus cherry"""
        self.cherry_active = True
        self.cherry_timer = 0
        print("Cherry spawned!")
    
    def update(self):
        if not self.game_over:
            # Update Pac-Man (pass ghosts for AI)
            self.pacman.update(self.ghosts)
            
            # Update ghost modes
            self.update_ghost_modes()
            
            # Update cherry timer
            if self.cherry_active:
                self.cherry_timer += 1
                if self.cherry_timer >= self.cherry_duration:
                    self.cherry_active = False
                    print("Cherry disappeared!")
            
            # Update all ghosts
            for ghost in self.ghosts:
                ghost.update(self.pacman, self.red_ghost)
            
            # Check for collisions
            self.check_collisions()
            
            # Check for food collection
            self.check_food_collection()
            
            if self.score >= 252:
                self.game_over = True
                print("Congratulations! You Win!")
    
    def draw(self):
        self.screen.fill(BLACK)
        
        # Draw map
        self.map.draw(self.screen)
        
        # Draw cherry if active
        if self.cherry_active:
            x = self.cherry_pos[0] * TILE_SIZE
            y = self.cherry_pos[1] * TILE_SIZE
            if self.cherry_img:
                self.screen.blit(self.cherry_img, (x, y))
            else:
                # Fallback to red circle
                center = (x + TILE_SIZE // 2, y + TILE_SIZE // 2)
                pygame.draw.circle(self.screen, (255, 0, 0), center, TILE_SIZE // 3)
        
        # Draw sensing area if enabled (before Pac-Man so it's behind)
        if self.show_sensing:
            self.pacman.draw_sensing_area(self.screen, self.ghosts)
        
        # Draw ghost paths if enabled
        if self.show_paths:
            self.draw_ghost_paths()
        
        # Draw Pac-Man
        self.pacman.draw(self.screen)
        
        # Draw all ghosts
        for ghost in self.ghosts:
            ghost.draw(self.screen)
        
        # Draw score
        font = pygame.font.Font(None, 30)
        score_text = font.render(f"Score: {self.score}", True, (255, 255, 255))
        self.screen.blit(score_text, (1, 1))
        
        # Draw UI panel
        self.draw_ui_panel()
        
        # Draw game over message
        if self.game_over:
            game_over_text = font.render("GAME OVER - Press R to restart", True, (255, 0, 0))
            text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(game_over_text, text_rect)
        
        pygame.display.flip()
    
    def draw_ui_panel(self):
        """Draw the UI panel with ghost algorithm controls"""
        map_width = self.map.cols * TILE_SIZE
        panel_x = map_width
        panel_width = SCREEN_WIDTH - map_width
        panel_height = SCREEN_HEIGHT
        
        # Draw panel background
        panel_rect = pygame.Rect(panel_x, 0, panel_width, panel_height)
        pygame.draw.rect(self.screen, (40, 40, 40), panel_rect)
        pygame.draw.rect(self.screen, (255, 255, 255), panel_rect, 2)
        
        # Content alignment
        content_x = panel_x + 10
        
        # Draw title
        font = pygame.font.Font(None, 20)
        title_text = font.render("Ghost AI Controls", True, (255, 255, 255))
        self.screen.blit(title_text, (content_x, 20))
        
        # Draw visualization toggles status
        path_status = "ON" if self.show_paths else "OFF"
        sense_status = "ON" if self.show_sensing else "OFF"
        path_font = pygame.font.Font(None, 16)
        path_text = path_font.render(f"Paths (P): {path_status}", True, (255, 255, 255))
        sense_text = path_font.render(f"Sense (S): {sense_status}", True, (255, 255, 255))
        self.screen.blit(path_text, (content_x, 560))
        self.screen.blit(sense_text, (content_x, 580))
        
        # Draw ghost labels and buttons
        ghost_colors = ['red', 'pink', 'blue', 'yellow']
        ghost_names = ['Red Ghost', 'Pink Ghost', 'Blue Ghost', 'Yellow Ghost']
        
        for i, (ghost_color, ghost_name) in enumerate(zip(ghost_colors, ghost_names)):
            y_offset = 50 + i * 100
            
            # Draw ghost color indicator
            color_map = {
                'red': (255, 0, 0),
                'pink': (255, 184, 255),
                'blue': (0, 255, 255),
                'yellow': (255, 255, 0)
            }
            pygame.draw.circle(self.screen, color_map[ghost_color], (content_x + 5, y_offset + 10), 8)
            
            # Draw ghost label
            label_font = pygame.font.Font(None, 18)
            label_text = label_font.render(ghost_name, True, (255, 255, 255))
            self.screen.blit(label_text, (content_x + 20, y_offset))
            
            # Draw algorithm buttons
            for button in self.ghost_buttons[ghost_color]:
                button.draw(self.screen)
        
        # Draw Pac-Man AI Controls section
        pacman_y_offset = 440
        pacman_title = font.render("Pac-Man AI", True, (255, 255, 0))
        self.screen.blit(pacman_title, (content_x, pacman_y_offset))
        
        # Draw Pac-Man AI buttons
        for button in self.pacman_buttons:
            button.draw(self.screen)
    
    def draw_ghost_paths(self):
        """Draw the paths of all ghosts for visualization"""
        # Define color mapping for ghost paths
        ghost_path_colors = {
            'red': (255, 100, 100),      # Light red
            'pink': (255, 150, 255),     # Light pink
            'blue': (100, 200, 255),     # Light blue
            'yellow': (255, 255, 100)    # Light yellow
        }
        
        for ghost in self.ghosts:
            if ghost.path and len(ghost.path) > 0:
                # Get the appropriate color for this ghost's path
                path_color = ghost_path_colors.get(ghost.color, (128, 128, 128))
                
                # Draw path as connected lines and dots
                for i, node in enumerate(ghost.path):
                    # Calculate pixel position for this node
                    pixel_x = node[0] * TILE_SIZE + TILE_SIZE // 2
                    pixel_y = node[1] * TILE_SIZE + TILE_SIZE // 2
                    
                    # Draw a small circle at each path node
                    pygame.draw.circle(self.screen, path_color, (pixel_x, pixel_y), 3)
                    
                    # Draw line to next node
                    if i < len(ghost.path) - 1:
                        next_node = ghost.path[i + 1]
                        next_pixel_x = next_node[0] * TILE_SIZE + TILE_SIZE // 2
                        next_pixel_y = next_node[1] * TILE_SIZE + TILE_SIZE // 2
                        pygame.draw.line(self.screen, path_color, 
                                       (pixel_x, pixel_y), (next_pixel_x, next_pixel_y), 2)
                
                # Highlight the current target node (next position in path)
                if ghost.path_index < len(ghost.path):
                    current_target = ghost.path[ghost.path_index]
                    target_x = current_target[0] * TILE_SIZE + TILE_SIZE // 2
                    target_y = current_target[1] * TILE_SIZE + TILE_SIZE // 2
                    pygame.draw.circle(self.screen, (255, 255, 255), (target_x, target_y), 5, 2)
    
    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()

# Main execution
if __name__ == "__main__":
    game = PacManGame()
    game.run()