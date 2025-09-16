#!/usr/bin/env python3
"""
ML Trainer Module

Provides functionality to train the ML evaluation function using past game data.
"""

import numpy as np
import os
import pickle
from ai_engine import MinimaxAI

class MLTrainer:
    """Trainer for ML-based board evaluation"""
    
    def __init__(self, game_type='chess'):
        """Initialize the trainer
        
        Args:
            game_type: Type of game ('chess' or 'checkers')
        """
        self.game_type = game_type
        self.game_records = []
        self.load_records()
    
    def add_game_record(self, board_features, evaluation):
        """Add a game record for training
        
        Args:
            board_features: Features extracted from the board
            evaluation: The actual evaluation/outcome
        """
        self.game_records.append((board_features, evaluation))
        self.save_records()
    
    def add_game_records_from_pgn(self, pgn_file):
        """Extract training data from PGN file (for chess)
        
        Args:
            pgn_file: Path to PGN file
        """
        if self.game_type != 'chess':
            print("PGN import only supported for chess")
            return
        
        try:
            import chess.pgn
            
            # Open PGN file
            with open(pgn_file) as f:
                while True:
                    game = chess.pgn.read_game(f)
                    if game is None:
                        break
                    
                    # Get result
                    result = game.headers.get("Result")
                    if result == "1-0":
                        game_result = 1  # White wins
                    elif result == "0-1":
                        game_result = -1  # Black wins
                    else:
                        game_result = 0  # Draw
                    
                    # Process moves and positions
                    board = game.board()
                    for move in game.mainline_moves():
                        board.push(move)
                        
                        # Skip early game positions
                        if board.fullmove_number < 10:
                            continue
                        
                        # Extract features
                        features = self._extract_chess_features(board)
                        
                        # Calculate position evaluation based on result and move number
                        # The closer to the end, the more accurate the evaluation
                        progress = min(board.fullmove_number / 40, 1.0)  # Game progress factor
                        evaluation = game_result * progress
                        
                        # Add to records
                        self.game_records.append((features, evaluation))
            
            print(f"Added {len(self.game_records)} records from PGN file")
            self.save_records()
            
        except ImportError:
            print("chess.pgn module not available")
        except Exception as e:
            print(f"Error processing PGN file: {e}")
    
    def _extract_chess_features(self, board):
        """Extract features from chess board
        
        Args:
            board: chess.Board instance
        
        Returns:
            List of features
        """
        # Count pieces by type and color
        features = [0] * 12  # 6 piece types * 2 colors
        for piece in board.piece_map().values():
            idx = piece.piece_type - 1
            if not piece.color:  # Black
                idx += 6
            features[idx] += 1
        
        # Add control of center
        center_squares = [27, 28, 35, 36]  # e4, d4, e5, d5
        center_control = 0
        for square in center_squares:
            attackers = board.attackers(True, square)  # White attackers
            defenders = board.attackers(False, square)  # Black attackers
            center_control += len(defenders) - len(attackers)
        
        features.append(center_control)
        return features
    
    def train_model(self):
        """Train the ML model using collected game records"""
        if not self.game_records:
            print("No game records available for training")
            return False
        
        # Create a dummy game instance for the AI
        if self.game_type == 'chess':
            from game_engine import ChessGame
            game = ChessGame()
        else:
            from game_engine import CheckersGame
            game = CheckersGame()
        
        # Create AI instance and train model
        ai = MinimaxAI(game, use_ml=True)
        success = ai.train_ml_model(self.game_records)
        
        return success
    
    def save_records(self):
        """Save game records to file"""
        filename = f"{self.game_type}_game_records.pkl"
        try:
            with open(filename, 'wb') as f:
                pickle.dump(self.game_records, f)
            print(f"Saved {len(self.game_records)} game records")
            return True
        except Exception as e:
            print(f"Error saving game records: {e}")
            return False
    
    def load_records(self):
        """Load game records from file"""
        filename = f"{self.game_type}_game_records.pkl"
        if os.path.exists(filename):
            try:
                with open(filename, 'rb') as f:
                    self.game_records = pickle.load(f)
                print(f"Loaded {len(self.game_records)} game records")
                return True
            except Exception as e:
                print(f"Error loading game records: {e}")
                self.game_records = []
                return False
        else:
            print("No saved game records found")
            self.game_records = []
            return False


def main():
    """Main function for standalone usage"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Train ML model for game evaluation')
    parser.add_argument('--game', type=str, choices=['chess', 'checkers'], default='chess',
                      help='Game type')
    parser.add_argument('--pgn', type=str, help='PGN file for training (chess only)')
    
    args = parser.parse_args()
    
    trainer = MLTrainer(game_type=args.game)
    
    if args.pgn and args.game == 'chess':
        trainer.add_game_records_from_pgn(args.pgn)
    
    success = trainer.train_model()
    if success:
        print("ML model trained successfully")
    else:
        print("ML model training failed")


if __name__ == "__main__":
    main()