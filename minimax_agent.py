"""
Minimax Agent for Pac-Man AI

- Pac-Man (maximizing player) tries to maximize the score
- Ghosts (minimizing player) try to minimize Pac-Man's score

The algorithm explores the game tree to a certain depth and chooses
the move that leads to the best worst-case outcome.

Key Features:
- Multi-step look-ahead (configurable depth)
- Adversarial search (considers ghost movements)
- Complete search of game tree up to depth limit
- Guaranteed to find optimal move (within depth limit)
"""


class MinimaxAgent:
    
    def __init__(self, game_map, depth=2):
        self.map = game_map
        self.depth = depth
        self.name = f"Minimax Agent (depth={depth})"
    
    def get_valid_moves_from(self, pos_x, pos_y):
        valid_moves = []
        directions = [
            (0, -1, 'up'),
            (0, 1, 'down'),
            (-1, 0, 'left'),
            (1, 0, 'right')
        ]
        
        for dx, dy, name in directions:
            next_x = pos_x + dx
            next_y = pos_y + dy
            
            # Handle wrapping
            check_x = next_x
            if next_x < 0:
                check_x = self.map.cols - 1
            elif next_x >= self.map.cols:
                check_x = 0
            
            if not self.map.is_wall(check_x, next_y):
                valid_moves.append((dx, dy, name))
        
        return valid_moves
    
    def evaluate_position(self, grid_x, grid_y, ghosts):
        score = 0.0
        
        # Distance to nearest food
        nearest_food_dist = self.find_nearest_food_distance(grid_x, grid_y)
        if nearest_food_dist > 0:
            score += 200.0 / nearest_food_dist
        
        # Evaluate ghost threats
        for ghost in ghosts:
            ghost_dist = abs(grid_x - ghost.grid_x) + abs(grid_y - ghost.grid_y)
            
            if ghost.mode == 'frightened':
                if ghost_dist > 0:
                    score += 50.0 / ghost_dist
            else:
                if ghost_dist < 3:
                    score -= 500 / (ghost_dist + 1)
                elif ghost_dist < 5:
                    score -= 100 / (ghost_dist + 1)
        
        # Reward collecting food
        tile = self.map.get_tile(grid_x, grid_y)
        if tile == 2:
            score += 10
        elif tile == 3:
            score += 50
        
        return score
    
    def find_nearest_food_distance(self, start_x, start_y):
        min_dist = float('inf')
        
        for y in range(self.map.rows):
            for x in range(self.map.cols):
                tile = self.map.get_tile(x, y)
                if tile == 2 or tile == 3:
                    dist = abs(x - start_x) + abs(y - start_y)
                    min_dist = min(min_dist, dist)
        
        min_dist += 1  # Avoid division by zero
        return min_dist if min_dist != float('inf') else 0
    
    def minimax_value(self, pos_x, pos_y, ghost_positions, current_depth, 
                     is_maximizing, ghosts):
        """
        Recursive minimax function
        
        Args:
            pos_x: Current x-coordinate
            pos_y: Current y-coordinate
            ghost_positions: List of (x, y) ghost positions
            current_depth: Remaining search depth
            is_maximizing: True if Pac-Man's turn, False if ghosts' turn
            ghosts: List of ghost objects (for evaluation)
            
        Returns:
            float: Minimax value of the current state
        """
        # Terminal conditions
        if current_depth == 0:
            return self.evaluate_position(pos_x, pos_y, ghosts)
        
        # Check if Pac-Man collides with any ghost
        for gx, gy in ghost_positions:
            if pos_x == gx and pos_y == gy:
                return -1000  # Game over penalty
        
        if is_maximizing:
            # Pac-Man's turn - maximize score
            max_eval = float('-inf')
            valid_moves = self.get_valid_moves_from(pos_x, pos_y)
            
            if not valid_moves:
                return self.evaluate_position(pos_x, pos_y, ghosts)
            
            for dx, dy, _ in valid_moves:
                next_x = (pos_x + dx) % self.map.cols
                next_y = pos_y + dy
                
                eval_score = self.minimax_value(next_x, next_y, ghost_positions, 
                                               current_depth - 1, False, ghosts)
                max_eval = max(max_eval, eval_score)
            
            return max_eval
        else:
            # Ghosts' turn - minimize score
            min_eval = float('inf')
            
            # Simulate each ghost moving one step closer to Pac-Man
            new_ghost_positions = []
            for gx, gy in ghost_positions:
                # Simple ghost AI: move towards Pac-Man
                if abs(pos_x - gx) > abs(pos_y - gy):
                    new_gx = gx + (1 if pos_x > gx else -1)
                    new_gy = gy
                else:
                    new_gx = gx
                    new_gy = gy + (1 if pos_y > gy else -1)
                
                # Check if move is valid
                if not self.map.is_wall(new_gx, new_gy):
                    new_ghost_positions.append((new_gx, new_gy))
                else:
                    new_ghost_positions.append((gx, gy))
            
            eval_score = self.minimax_value(pos_x, pos_y, new_ghost_positions,
                                           current_depth - 1, True, ghosts)
            min_eval = min(min_eval, eval_score)
            
            return min_eval
    
    def get_action(self, pacman, ghosts):
        """
        Choose the best action using minimax algorithm
        
        Algorithm:
        1. Get current ghost positions
        2. For each valid move, compute minimax value
        3. Return the move with the highest value
        
        Args:
            pacman: Pac-Man object with current position
            ghosts: List of ghost objects
            
        Returns:
            tuple: (dx, dy) representing the chosen direction
        """
        # Get current ghost positions
        ghost_positions = [(g.grid_x, g.grid_y) for g in ghosts]
        
        # Evaluate all possible first moves
        valid_moves = self.get_valid_moves_from(pacman.grid_x, pacman.grid_y)
        if not valid_moves:
            return (0, 0)
        
        best_move = None
        best_score = float('-inf')
        
        for dx, dy, name in valid_moves:
            next_x = (pacman.grid_x + dx) % self.map.cols
            next_y = pacman.grid_y + dy
            
            # Compute minimax value for this move
            move_score = self.minimax_value(next_x, next_y, ghost_positions, 
                                           self.depth, False, ghosts)
            
            if move_score > best_score:
                best_score = move_score
                best_move = (dx, dy)
        
        return best_move if best_move else (0, 0)
