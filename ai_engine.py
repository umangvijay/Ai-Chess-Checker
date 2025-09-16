#!/usr/bin/env python3
"""
AI Engine Module

Implements the Minimax algorithm with Alpha-Beta pruning for game AI.
Also includes machine learning capabilities for board evaluation.
"""

import random
import numpy as np
from sklearn.linear_model import LinearRegression
import pickle
import os

class MinimaxAI:
    """AI using Minimax algorithm with Alpha-Beta pruning with different play styles"""
    
    def __init__(self, game, difficulty=3, use_ml=False, play_style=None):
        """Initialize the AI
        
        Args:
            game: The game instance
            difficulty: AI difficulty level (1-5)
            use_ml: Whether to use ML-based evaluation
            play_style: AI play style (Beginner, Casual, Intermediate, Advanced, Expert)
        """
        self.game = game
        self.difficulty = difficulty
        self.use_ml = use_ml
        
        # Set search depth based on difficulty
        self.max_depth = self.difficulty + 1
        
        # Set AI personality/style based on difficulty or explicit play_style
        self.play_style = self.set_play_style(difficulty, play_style)
        
        # ML model for evaluation
        self.ml_model = None
        if self.use_ml:
            self.load_ml_model()
    
    def set_play_style(self, difficulty, play_style=None):
        """Set AI play style based on difficulty level or explicit play style
        
        Different play styles emphasize different aspects of gameplay:
        - Beginner: Makes random moves with occasional good moves
        - Casual: Balanced but makes occasional mistakes
        - Intermediate: Balanced with focus on material
        - Advanced: Aggressive with focus on attacking
        - Expert: Strategic with long-term planning
        
        Args:
            difficulty: AI difficulty level (1-5)
            play_style: Explicit play style to use (overrides difficulty-based selection)
        
        Returns:
            Dictionary with play style parameters
        """
        styles = {
            1: {  # Beginner
                'name': 'Beginner',
                'randomness': 0.3,       # High randomness
                'material_weight': 1.0,   # Basic material evaluation
                'position_weight': 0.2,   # Little positional understanding
                'mobility_weight': 0.1,   # Little mobility consideration
                'attack_weight': 0.1,     # Little attacking consideration
                'defense_weight': 0.3,    # Some defensive instinct
                'mistake_chance': 0.25    # High chance of mistakes
            },
            2: {  # Casual
                'name': 'Casual',
                'randomness': 0.15,       # Some randomness
                'material_weight': 1.0,   # Standard material evaluation
                'position_weight': 0.4,   # Some positional understanding
                'mobility_weight': 0.3,   # Some mobility consideration
                'attack_weight': 0.3,     # Some attacking consideration
                'defense_weight': 0.5,    # Decent defensive play
                'mistake_chance': 0.15    # Occasional mistakes
            },
            3: {  # Intermediate
                'name': 'Intermediate',
                'randomness': 0.05,       # Little randomness
                'material_weight': 1.0,   # Standard material evaluation
                'position_weight': 0.7,   # Good positional understanding
                'mobility_weight': 0.5,   # Good mobility consideration
                'attack_weight': 0.5,     # Balanced attacking
                'defense_weight': 0.7,    # Good defensive play
                'mistake_chance': 0.05    # Few mistakes
            },
            4: {  # Advanced
                'name': 'Advanced',
                'randomness': 0.02,       # Very little randomness
                'material_weight': 0.9,   # Slightly less focus on material
                'position_weight': 0.8,   # Strong positional understanding
                'mobility_weight': 0.7,   # Strong mobility consideration
                'attack_weight': 0.9,     # Aggressive attacking
                'defense_weight': 0.6,    # Less focus on defense
                'mistake_chance': 0.02    # Rare mistakes
            },
            5: {  # Expert
                'name': 'Expert',
                'randomness': 0.0,        # No randomness
                'material_weight': 0.8,   # Less focus on material
                'position_weight': 1.0,   # Excellent positional understanding
                'mobility_weight': 0.9,   # Excellent mobility consideration
                'attack_weight': 0.8,     # Strategic attacking
                'defense_weight': 0.8,    # Strategic defense
                'mistake_chance': 0.0     # No deliberate mistakes
            }
        }
        
        # If explicit play_style is provided, use it instead of difficulty-based selection
        if play_style:
            for style_id, style_data in styles.items():
                if style_data['name'] == play_style:
                    return style_data
        
        return styles.get(difficulty, styles[3])  # Default to Intermediate if invalid difficulty
    
    def get_best_move(self):
        """Get the best move using Minimax with Alpha-Beta pruning with play style considerations"""
        valid_moves = self.game.get_valid_moves()
        if not valid_moves:
            return None
        
        # Occasionally make a mistake based on difficulty level
        if random.random() < self.play_style['mistake_chance']:
            # Choose a random move instead of the best one
            if hasattr(valid_moves, '__iter__'):
                return random.choice(list(valid_moves))
            else:
                return valid_moves[random.randint(0, len(valid_moves)-1)]
        
        best_score = float('-inf')
        best_move = None
        alpha = float('-inf')
        beta = float('inf')
        
        # Add randomness based on play style
        if hasattr(valid_moves, '__iter__'):
            valid_moves = list(valid_moves)
            random.shuffle(valid_moves)
        
        # Store all moves and their scores to allow for style-based selection
        move_scores = []
        
        for move in valid_moves:
            # Simulate the move - handle different game types
            if hasattr(self.game, 'board') and isinstance(self.game.board, np.ndarray):
                # Checkers game - simulate move
                from_pos, to_pos = move
                # Save original board state
                original_board = self.game.board.copy()
                # Simulate the move
                piece = self.game.board[from_pos[0]][from_pos[1]]
                self.game.board[from_pos[0]][from_pos[1]] = 0
                self.game.board[to_pos[0]][to_pos[1]] = piece
                
                # Evaluate using Minimax
                score = self.minimax(self.max_depth - 1, False, alpha, beta)
                
                # Restore original board state
                self.game.board = original_board
            else:
                # Chess game - use chess library's push/pop
                self.game.board.push(move)
                
                # Evaluate using Minimax
                score = self.minimax(self.max_depth - 1, False, alpha, beta)
                
                # Undo the move
                self.game.board.pop()
            
            # Apply randomness factor to score based on play style
            if self.play_style['randomness'] > 0:
                score += random.uniform(-self.play_style['randomness'], self.play_style['randomness'])
            
            # Store move and score
            move_scores.append((move, score))
            
            # Update best move
            if score > best_score:
                best_score = score
                best_move = move
            
            # Update alpha
            alpha = max(alpha, best_score)
        
        # If we have an aggressive style, sometimes choose a more aggressive move
        # even if it's not the absolute best
        if self.play_style['attack_weight'] > 0.7 and random.random() < 0.3 and len(move_scores) > 1:
            # Sort moves by score
            move_scores.sort(key=lambda x: x[1], reverse=True)
            # Choose from top 3 moves with preference to aggressive ones
            top_moves = move_scores[:min(3, len(move_scores))]
            return random.choice([m[0] for m in top_moves])
        
        return best_move
    
    def minimax(self, depth, is_maximizing, alpha, beta):
        """Minimax algorithm with Alpha-Beta pruning
        
        Args:
            depth: Current search depth
            is_maximizing: Whether current player is maximizing
            alpha: Alpha value for pruning
            beta: Beta value for pruning
        
        Returns:
            The evaluated score
        """
        # Terminal conditions
        if depth == 0 or self.game.game_over:
            return self.evaluate_position()
        
        valid_moves = self.game.get_valid_moves()
        if not valid_moves:
            return self.evaluate_position()
        
        if is_maximizing:
            best_score = float('-inf')
            for move in valid_moves:
                # Make the move - handle different game types
                if hasattr(self.game, 'board') and isinstance(self.game.board, np.ndarray):
                    # Checkers game - move is a tuple of positions
                    from_pos, to_pos = move
                    self.game.make_move(from_pos, to_pos)
                else:
                    # Chess game - move is a chess.Move object
                    self.game.make_move(move)
                
                # Recursive evaluation
                score = self.minimax(depth - 1, False, alpha, beta)
                
                # Undo the move
                self.game.board.pop() if hasattr(self.game.board, 'pop') else None
                
                # Update best score
                best_score = max(score, best_score)
                
                # Alpha-Beta pruning
                alpha = max(alpha, best_score)
                if beta <= alpha:
                    break
            
            return best_score
        else:
            best_score = float('inf')
            for move in valid_moves:
                # Make the move - handle different game types
                if hasattr(self.game, 'board') and isinstance(self.game.board, np.ndarray):
                    # Checkers game - move is a tuple of positions
                    from_pos, to_pos = move
                    self.game.make_move(from_pos, to_pos)
                else:
                    # Chess game - move is a chess.Move object
                    self.game.make_move(move)
                
                # Recursive evaluation
                score = self.minimax(depth - 1, True, alpha, beta)
                
                # Undo the move
                self.game.board.pop() if hasattr(self.game.board, 'pop') else None
                
                # Update best score
                best_score = min(score, best_score)
                
                # Alpha-Beta pruning
                beta = min(beta, best_score)
                if beta <= alpha:
                    break
            
            return best_score
    
    def evaluate_position(self):
        """Evaluate the current board position with play style considerations
        
        Returns:
            Score for the current position (positive for AI advantage)
        """
        if self.use_ml and self.ml_model is not None:
            base_score = self.ml_evaluate()
        else:
            base_score = self.game.evaluate_board()
        
        # Apply play style weights to the evaluation
        # Material consideration is already in the base score
        material_score = base_score * self.play_style['material_weight']
        
        # Calculate additional scores based on game state
        position_score = self.calculate_position_score()
        mobility_score = self.calculate_mobility_score()
        attack_score = self.calculate_attack_score()
        defense_score = self.calculate_defense_score()
        
        # Combine all scores based on play style weights
        total_score = (
            material_score +
            position_score * self.play_style['position_weight'] +
            mobility_score * self.play_style['mobility_weight'] +
            attack_score * self.play_style['attack_weight'] +
            defense_score * self.play_style['defense_weight']
        )
        
        return total_score
        
    def calculate_position_score(self):
        """Calculate positional score based on piece placement
        
        Returns:
            Position score (positive for AI advantage)
        """
        # This is a simplified implementation
        # In a real implementation, you would evaluate piece positions based on
        # piece-square tables, control of center, pawn structure, etc.
        
        # For chess, we'll use a simple heuristic: pieces in/near center are good
        if hasattr(self.game, 'board') and hasattr(self.game.board, 'piece_map'):
            # This is for chess (python-chess)
            position_score = 0
            center_squares = [27, 28, 35, 36]  # e4, d4, e5, d5 in 0-63 notation
            near_center = [18, 19, 20, 21, 26, 29, 34, 37, 42, 43, 44, 45]  # Squares adjacent to center
            
            for square, piece in self.game.board.piece_map().items():
                # Bonus for controlling center
                if square in center_squares:
                    position_score += 0.3 * (1 if piece.color else -1)
                elif square in near_center:
                    position_score += 0.15 * (1 if piece.color else -1)
            
            return position_score
        else:
            # Generic implementation for other games
            return 0
    
    def calculate_mobility_score(self):
        """Calculate mobility score based on number of legal moves
        
        Returns:
            Mobility score (positive for AI advantage)
        """
        # Save current state
        current_player = self.game.current_player if hasattr(self.game, 'current_player') else None
        
        # Count AI's moves
        ai_moves = len(self.game.get_valid_moves())
        
        # Switch to opponent and count their moves
        if hasattr(self.game, 'switch_player') and current_player is not None:
            self.game.switch_player()
            opponent_moves = len(self.game.get_valid_moves())
            # Switch back
            self.game.switch_player()
        else:
            # If we can't switch players, assume equal mobility
            opponent_moves = ai_moves
        
        # Normalize the score
        mobility_score = (ai_moves - opponent_moves) / max(1, ai_moves + opponent_moves)
        return mobility_score
    
    def calculate_attack_score(self):
        """Calculate attack score based on threats and attacking potential
        
        Returns:
            Attack score (positive for AI advantage)
        """
        # This is a simplified implementation
        # In a real implementation, you would count attacks on opponent pieces,
        # threats, and attacking potential
        
        # For now, we'll use a simple approximation based on valid moves
        # that capture opponent pieces
        
        attack_score = 0
        valid_moves = self.game.get_valid_moves()
        
        # Check if the moves are in a format we can analyze
        if hasattr(valid_moves, '__iter__'):
            for move in valid_moves:
                # Check if move is a capture in chess
                if hasattr(move, 'is_capture') and move.is_capture():
                    attack_score += 0.1
                # For other games, we would need game-specific logic
        
        return attack_score
    
    def calculate_defense_score(self):
        """Calculate defense score based on piece safety and defensive structure
        
        Returns:
            Defense score (positive for AI advantage)
        """
        # This is a simplified implementation
        # In a real implementation, you would evaluate king safety,
        # piece protection, and defensive structures
        
        # For now, we'll return a simple approximation
        # In chess, we could check if the king is castled, if pawns protect the king, etc.
        
        defense_score = 0
        
        # Check if this is chess and if the king is castled
        if hasattr(self.game, 'board') and hasattr(self.game.board, 'is_castled'):
            # Bonus for castled king
            if self.game.board.is_castled(True):  # True for white
                defense_score += 0.5
            if self.game.board.is_castled(False):  # False for black
                defense_score -= 0.5
        
        return defense_score
    
    def ml_evaluate(self):
        """Evaluate board using machine learning model"""
        # Extract features from current board
        features = self.extract_features()
        
        # Use ML model to predict evaluation
        if self.ml_model is not None:
            try:
                return self.ml_model.predict([features])[0]
            except Exception as e:
                print(f"ML evaluation error: {e}")
                # Fall back to standard evaluation
                return self.game.evaluate_board()
        else:
            return self.game.evaluate_board()
    
    def extract_features(self):
        """Extract features from current board for ML evaluation"""
        # This is a simplified example - in a real implementation,
        # you would extract meaningful features based on the game state
        
        # For chess
        if hasattr(self.game, 'board') and hasattr(self.game.board, 'piece_map'):
            # Count pieces by type and color
            features = [0] * 12  # 6 piece types * 2 colors
            for piece in self.game.board.piece_map().values():
                idx = piece.piece_type - 1
                if not piece.color:  # Black (AI)
                    idx += 6
                features[idx] += 1
            
            # Add control of center
            center_squares = [27, 28, 35, 36]  # e4, d4, e5, d5
            center_control = 0
            for square in center_squares:
                attackers = self.game.board.attackers(True, square)  # White attackers
                defenders = self.game.board.attackers(False, square)  # Black attackers
                center_control += len(defenders) - len(attackers)
            
            features.append(center_control)
            return features
        
        # For checkers
        elif hasattr(self.game, 'board') and isinstance(self.game.board, np.ndarray):
            # Count pieces by type
            player_pieces = np.sum(self.game.board == 1)
            player_kings = np.sum(self.game.board == 2)
            ai_pieces = np.sum(self.game.board == 3)
            ai_kings = np.sum(self.game.board == 4)
            
            # Calculate piece advantage
            piece_advantage = (ai_pieces + 2*ai_kings) - (player_pieces + 2*player_kings)
            
            # Calculate positional advantage (pieces closer to promotion)
            player_positions = np.where(self.game.board == 1)
            ai_positions = np.where(self.game.board == 3)
            
            player_promotion_distance = np.sum(player_positions[0]) if len(player_positions[0]) > 0 else 0
            ai_promotion_distance = np.sum(7 - ai_positions[0]) if len(ai_positions[0]) > 0 else 0
            
            positional_advantage = ai_promotion_distance - player_promotion_distance
            
            return [player_pieces, player_kings, ai_pieces, ai_kings, 
                    piece_advantage, positional_advantage]
        
        # Default fallback
        return [0]
    
    def load_ml_model(self):
        """Load the trained ML model if available"""
        model_path = 'ml_model.pkl'
        if os.path.exists(model_path):
            try:
                with open(model_path, 'rb') as f:
                    self.ml_model = pickle.load(f)
                print("ML model loaded successfully")
            except Exception as e:
                print(f"Error loading ML model: {e}")
                self.ml_model = None
        else:
            print("No ML model found, using standard evaluation")
            self.ml_model = None
    
    def train_ml_model(self, game_records):
        """Train ML model on game records
        
        Args:
            game_records: List of (board_features, evaluation) tuples
        """
        if not game_records:
            print("No game records to train on")
            return False
        
        # Extract features and labels
        X = [record[0] for record in game_records]
        y = [record[1] for record in game_records]
        
        # Train a linear regression model
        self.ml_model = LinearRegression()
        self.ml_model.fit(X, y)
        
        # Save the model
        try:
            with open('ml_model.pkl', 'wb') as f:
                pickle.dump(self.ml_model, f)
            print("ML model trained and saved successfully")
            return True
        except Exception as e:
            print(f"Error saving ML model: {e}")
            return False