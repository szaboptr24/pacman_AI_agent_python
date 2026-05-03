"""
Reflex Agent for Pac-Man AI

A reflex agent evaluates immediate successor states and chooses the action
that leads to the best state based on an evaluation function. It does not
plan ahead or consider future consequences beyond the immediate next state.

Key Features:
- Evaluates all possible immediate moves
- Uses a heuristic evaluation function
- Considers ghost threats and food proximity
- No look-ahead or planning
"""


class ReflexAgent:
    
    def __init__(self, game_map):
        self.map = game_map
        self.name = "Reflex Agent"
    
    def get_valid_moves(self, grid_x, grid_y):
        valid_moves = []
        directions = [
            (0, -1, 'up'),
            (0, 1, 'down'),
            (-1, 0, 'left'),
            (1, 0, 'right')
        ]
        
        for dx, dy, name in directions:
            next_x = grid_x + dx
            next_y = grid_y + dy
            
            # Handle wrapping for horizontal movement
            check_x = next_x
            if next_x < 0:
                check_x = self.map.cols - 1
            elif next_x >= self.map.cols:
                check_x = 0
            
            if not self.map.is_wall(check_x, next_y):
                valid_moves.append((dx, dy, name))
        
        return valid_moves
    
    def evaluate_position(self, grid_x, grid_y, ghosts):
        """
        Heuristic evaluation function for a given position
        
        This function assigns a numeric score to a state, where higher
        scores indicate more desirable positions.
        
        Factors considered:
        1. Distance to nearest food (closer is better)
        2. Ghost threats (dangerous ghosts are avoided)
        3. Frightened ghosts (valuable to chase)
        4. Food at current position (bonus for eating)
        
        Args:
            grid_x: Grid x-coordinate to evaluate
            grid_y: Grid y-coordinate to evaluate
            ghosts: List of ghost objects
            
        Returns:
            float: Evaluation score (higher is better)
        """
        score = 0.0
        
        # Factor 1: Distance to nearest food (dots and power pellets)
        nearest_food_dist = self.find_nearest_food_distance(grid_x, grid_y)
        if nearest_food_dist > 0:
            score += 200.0 / nearest_food_dist  # Closer food = higher score
        
        # Factor 2: Evaluate ghost threats and opportunities
        for ghost in ghosts:
            ghost_dist = abs(grid_x - ghost.grid_x) + abs(grid_y - ghost.grid_y)
            
            if ghost.mode == 'frightened':
                # Chase frightened ghosts for bonus points
                if ghost_dist > 0:
                    score += 50.0 / ghost_dist
            else:
                # Avoid dangerous ghosts
                if ghost_dist < 3:
                    score -= 500 / (ghost_dist + 1)  # Very dangerous when close
                elif ghost_dist < 5:
                    score -= 100 / (ghost_dist + 1)  # Moderately dangerous
        
        # Factor 3: Reward collecting food at this position
        tile = self.map.get_tile(grid_x, grid_y)
        if tile == 2:  # Dot
            score += 10
        elif tile == 3:  # Power pellet
            score += 50
        
        print(score)
        return score
    
    def find_nearest_food_distance(self, start_x, start_y):
        min_dist = float('inf')
        
        for y in range(self.map.rows):
            for x in range(self.map.cols):
                tile = self.map.get_tile(x, y)
                if tile == 2 or tile == 3:  # Dot or power pellet
                    dist = abs(x - start_x) + abs(y - start_y)
                    min_dist = min(min_dist, dist)
        

        min_dist += 1 # Prevent division by zero
        return min_dist if min_dist != float('inf') else 0
    
    def get_action(self, pacman, ghosts):
        """
        Choose the best action based on immediate successor evaluation
        
        Algorithm:
        1. Get all valid moves from current position
        2. For each move, evaluate the resulting position
        3. Return the move with the highest evaluation score
        
        Args:
            pacman: Pac-Man object with current position
            ghosts: List of ghost objects
            
        Returns:
            tuple: (dx, dy) representing the chosen direction
        """
        valid_moves = self.get_valid_moves(pacman.grid_x, pacman.grid_y)
        
        if not valid_moves:
            return (0, 0)  # No valid moves, stay in place
        
        best_move = None
        best_score = float('-inf')
        
        # Evaluate each possible move
        for dx, dy, name in valid_moves:
            next_x = pacman.grid_x + dx
            next_y = pacman.grid_y + dy
            
            # Handle wrapping for evaluation
            if next_x < 0:
                next_x = self.map.cols - 1
            elif next_x >= self.map.cols:
                next_x = 0
            
            # Evaluate this position
            move_score = self.evaluate_position(next_x, next_y, ghosts)
            
            if move_score > best_score:
                best_score = move_score
                best_move = (dx, dy)
        
        return best_move if best_move else (0, 0)
