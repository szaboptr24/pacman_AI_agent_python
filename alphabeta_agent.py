"""
Alpha-Beta Pruning Agent for Pac-Man AI

Alpha-Beta Pruning is an optimization of the Minimax algorithm that
reduces the number of nodes evaluated in the game tree by pruning
branches that cannot influence the final decision.

Key Concepts:
- Alpha: Best value found so far for the maximizer
- Beta: Best value found so far for the minimizer
- Pruning: Skip evaluating branches when alpha >= beta

Benefits over Minimax:
- Same optimal result as Minimax
- Significantly faster (can search deeper)
- Reduces computational complexity from O(b^d) to O(b^(d/2)) in best case
  where b is branching factor and d is depth

Key Features:
- Multi-step look-ahead (deeper than minimax due to efficiency)
- Adversarial search with pruning
- Optimal move selection
- Much faster than standard minimax
"""


class AlphaBetaAgent:
    
    def __init__(self, game_map, depth=3):
        self.map = game_map
        self.depth = depth
        self.name = f"Alpha-Beta Agent (depth={depth})"
        self.nodes_pruned = 0  # Track pruning efficiency
    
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
        """
        Heuristic evaluation function for terminal states
        
        Args:
            grid_x: Grid x-coordinate to evaluate
            grid_y: Grid y-coordinate to evaluate
            ghosts: List of ghost objects
            
        Returns:
            float: Evaluation score
        """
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
        """
        Find Manhattan distance to nearest food
        
        Args:
            start_x: Starting x-coordinate
            start_y: Starting y-coordinate
            
        Returns:
            int: Distance to nearest food
        """
        min_dist = float('inf')
        
        for y in range(self.map.rows):
            for x in range(self.map.cols):
                tile = self.map.get_tile(x, y)
                if tile == 2 or tile == 3:
                    dist = abs(x - start_x) + abs(y - start_y)
                    min_dist = min(min_dist, dist)
        
        min_dist += 1  # Avoid division by zero
        return min_dist if min_dist != float('inf') else 0
    
    def alphabeta_value(self, pos_x, pos_y, ghost_positions, current_depth, 
                       is_maximizing, alpha, beta, ghosts):
        """
        Recursive alpha-beta pruning function
        
        Args:
            pos_x: Current x-coordinate
            pos_y: Current y-coordinate
            ghost_positions: List of (x, y) ghost positions
            current_depth: Remaining search depth
            is_maximizing: True if Pac-Man's turn, False if ghosts' turn
            alpha: Best value for maximizer (Pac-Man)
            beta: Best value for minimizer (Ghosts)
            ghosts: List of ghost objects (for evaluation)
            
        Returns:
            float: Alpha-beta value of the current state
        """
        # Terminal conditions
        if current_depth == 0:
            return self.evaluate_position(pos_x, pos_y, ghosts)
        
        # Check collision with ghosts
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
                
                eval_score = self.alphabeta_value(next_x, next_y, ghost_positions,
                                                 current_depth - 1, False, 
                                                 alpha, beta, ghosts)
                max_eval = max(max_eval, eval_score)
                alpha = max(alpha, eval_score)
                
                # Beta cutoff: Minimizer will never allow this branch
                if beta <= alpha:
                    self.nodes_pruned += 1
                    break  # Prune remaining branches
            
            return max_eval
        else:
            # Ghosts' turn - minimize score
            min_eval = float('inf')
            
            # Simulate ghost movements towards Pac-Man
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
            
            eval_score = self.alphabeta_value(pos_x, pos_y, new_ghost_positions,
                                             current_depth - 1, True, 
                                             alpha, beta, ghosts)
            min_eval = min(min_eval, eval_score)
            beta = min(beta, eval_score)
            
            # Alpha cutoff: Maximizer will never allow this branch
            if beta <= alpha:
                self.nodes_pruned += 1
            
            return min_eval
    
    def get_action(self, pacman, ghosts):
        """
        Choose the best action using alpha-beta pruning
        
        Algorithm:
        1. Initialize alpha = -infinity, beta = +infinity
        2. For each valid move, compute alpha-beta value
        3. Update alpha as we find better moves
        4. Return the move with the highest value
        
        Args:
            pacman: Pac-Man object with current position
            ghosts: List of ghost objects
            
        Returns:
            tuple: (dx, dy) representing the chosen direction
        """
        # Reset pruning counter
        self.nodes_pruned = 0
        
        # Get current ghost positions
        ghost_positions = [(g.grid_x, g.grid_y) for g in ghosts]
        
        # Get valid moves
        valid_moves = self.get_valid_moves_from(pacman.grid_x, pacman.grid_y)
        if not valid_moves:
            return (0, 0)
        
        best_move = None
        best_score = float('-inf')
        alpha = float('-inf')
        beta = float('inf')
        
        for dx, dy, name in valid_moves:
            next_x = (pacman.grid_x + dx) % self.map.cols
            next_y = pacman.grid_y + dy
            
            # Compute alpha-beta value for this move
            move_score = self.alphabeta_value(next_x, next_y, ghost_positions, 
                                             self.depth, False, alpha, beta, ghosts)
            
            if move_score > best_score:
                best_score = move_score
                best_move = (dx, dy)
            
            # Update alpha for root level
            alpha = max(alpha, move_score)
        
        return best_move if best_move else (0, 0)
    
    def get_pruning_stats(self):
        """
        Get statistics about pruning efficiency
        
        Returns:
            dict: Statistics including nodes pruned
        """
        return {
            'nodes_pruned': self.nodes_pruned,
            'depth': self.depth,
            'agent_name': self.name
        }
