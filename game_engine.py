#!/usr/bin/env python3
"""
Game Engine Module

Contains the core game logic for chess and checkers games.
"""

import pygame
import numpy as np
import chess
import random
from ai_engine import MinimaxAI

class GameBase:
    """Base class for game implementations"""
    
    def __init__(self, difficulty=3, use_ml=False, two_player=False, time_limit=None, play_style=None):
        """Initialize the game
        
        Args:
            difficulty: AI difficulty level (1-5)
            use_ml: Whether to use ML-based evaluation
            two_player: Whether to play in two-player mode
            time_limit: Time limit per player in seconds (None for no limit)
            play_style: AI play style (Beginner, Casual, Intermediate, Advanced, Expert)
        """
        self.difficulty = difficulty
        self.use_ml = use_ml
        self.two_player = two_player
        self.time_limit = time_limit
        self.play_style = play_style
        
        # Only create AI if not in two-player mode
        if not two_player:
            self.ai = MinimaxAI(self, difficulty, use_ml, play_style)
        
        # Initialize pygame
        pygame.init()
        self.screen_size = 600
        # Increase screen height to accommodate time display
        self.screen_height = 650 if time_limit else 600
        self.screen = pygame.display.set_mode((self.screen_size, self.screen_height))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont('Arial', 36)
        self.small_font = pygame.font.SysFont('Arial', 24)
        
        # Game state
        self.selected_piece = None
        self.game_over = False
        self.player_turn = True  # True for player 1/white, False for player 2/black or AI
        
        # Point system
        self.player1_score = 0
        self.player2_score = 0
        
        # Draw detection
        self.position_history = []
        self.move_count = 0
        
        # Time control
        if time_limit:
            self.player1_time = time_limit
            self.player2_time = time_limit
            self.last_time = pygame.time.get_ticks()
    
    def run(self):
        """Main game loop"""
        running = True
        fps = 30  # Target FPS
        clock = pygame.time.Clock()
        ai_move_delay = 1000  # 1000ms delay for AI moves
        last_ai_move_time = 0
        last_frame_time = pygame.time.get_ticks()
        frame_time = 1000 // fps  # Time per frame in ms
        ai_move_scheduled = False
        
        # Draw initial board
        self.draw_board()
        pygame.display.flip()
        
        while running:
            current_time = pygame.time.get_ticks()
            dt = clock.tick(fps) / 1000.0  # Delta time in seconds
            
            # Process all events in the queue
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    break
                
                # Handle mouse clicks only on player's turn
                if event.type == pygame.MOUSEBUTTONDOWN and not self.game_over and self.player_turn:
                    self.handle_mouse_click(pygame.mouse.get_pos())
                    self.draw_board()
                    pygame.display.flip()
                
                # Handle AI move timer
                elif event.type == pygame.USEREVENT and not self.game_over and not self.player_turn:
                    pygame.time.set_timer(pygame.USEREVENT, 0)  # Clear the timer
                    try:
                        self.make_ai_move()
                        ai_move_scheduled = False
                        self.draw_board()
                        pygame.display.flip()
                    except Exception as e:
                        print(f"Error in AI move: {e}")
                        self.game_over = True
            
            # Schedule AI move if it's AI's turn and no move is scheduled
            if not self.game_over and not self.two_player and not self.player_turn and not ai_move_scheduled:
                current_time = pygame.time.get_ticks()
                if current_time - last_ai_move_time >= ai_move_delay:
                    pygame.time.set_timer(pygame.USEREVENT, 100)
                    ai_move_scheduled = True
                    last_ai_move_time = current_time
            
            # Update time if time control is enabled
            if self.time_limit and not self.game_over:
                self.update_time(dt)
            
            # Cap the frame rate
            elapsed = current_time - last_frame_time
            if elapsed < frame_time:
                pygame.time.delay(max(1, frame_time - elapsed - 1))
            last_frame_time = pygame.time.get_ticks()
            
            # Small delay to prevent CPU hogging
            pygame.time.delay(5)
        
        # Clean up pygame resources
        pygame.quit()
        
        pygame.quit()
    
    def handle_mouse_click(self, pos):
        """Handle mouse click event"""
        raise NotImplementedError("Subclasses must implement this method")
    
    def make_ai_move(self):
        """Make AI move"""
        move = self.ai.get_best_move()
        if move:
            # Handle different move formats for different games
            if hasattr(self, 'board') and isinstance(self.board, np.ndarray):
                # Checkers game - move is a tuple of positions
                from_pos, to_pos = move
                print(f"AI is moving from {from_pos} to {to_pos}")
                move_notation = self.make_move(from_pos, to_pos, is_ai_move=True)
                
                # Check if the game is over after AI move
                if not self.game_over:
                    self.player_turn = True
            else:
                # Chess game - move is a chess.Move object
                move_notation = self.make_move(move, is_ai_move=True)
                self.player_turn = True
            
            # Return the move notation for potential UI display
            return move_notation
    
    def draw_board(self):
        # Fill background
        self.screen.fill((50, 50, 50))
        """Draw the game board"""
        raise NotImplementedError("Subclasses must implement this method")
    
    def update_time(self, dt):
        """Update game time and check for time-based game over
        
        Args:
            dt: Time delta in seconds
            
        Returns:
            bool: True if time display needs to be updated, False otherwise
        """
        time_updated = False
        
        if self.player_turn:
            self.player1_time -= dt
            if self.player1_time <= 0:
                self.player1_time = 0
                self.game_over = True
                print("Player 2 wins on time!")
                time_updated = True
        else:
            self.player2_time -= dt
            if self.player2_time <= 0:
                self.player2_time = 0
                self.game_over = True
                print("Player 1 wins on time!")
                time_updated = True
                
        return time_updated
    
    def draw_time_control(self):
        """Draw time control information"""
        if self.time_limit:
            # Draw player 1 time
            player1_mins = int(self.player1_time // 60)
            player1_secs = int(self.player1_time % 60)
            player1_text = f"Player 1: {player1_mins:02d}:{player1_secs:02d}"
            player1_surface = self.small_font.render(player1_text, True, (255, 255, 255))
            self.screen.blit(player1_surface, (10, self.screen_size + 10))
            
            # Draw player 2 time
            player2_mins = int(self.player2_time // 60)
            player2_secs = int(self.player2_time % 60)
            player2_text = f"Player 2: {player2_mins:02d}:{player2_secs:02d}"
            player2_surface = self.small_font.render(player2_text, True, (255, 255, 255))
            self.screen.blit(player2_surface, (self.screen_size - 150, self.screen_size + 10))
            
            # Indicate current player's turn
            turn_text = "Player 1's turn" if self.player_turn else "Player 2's turn"
            turn_surface = self.small_font.render(turn_text, True, (255, 255, 0))
            self.screen.blit(turn_surface, (self.screen_size // 2 - 60, self.screen_size + 10))
    
    def make_move(self, move):
        """Make a move on the board"""
        raise NotImplementedError("Subclasses must implement this method")
    
    def get_valid_moves(self, position=None):
        """Get valid moves for a position"""
        raise NotImplementedError("Subclasses must implement this method")
    
    def evaluate_board(self):
        """Evaluate the current board position"""
        raise NotImplementedError("Subclasses must implement this method")


class ChessGame(GameBase):
    """Chess game implementation"""
    
    def __init__(self, difficulty=3, use_ml=False, two_player=False, time_limit=None, play_style=None):
        super().__init__(difficulty, use_ml, two_player, time_limit, play_style)
        self.board = chess.Board()
        game_type = "Two-Player" if two_player else "AI"
        style_text = f" ({play_style})" if play_style and not two_player else ""
        pygame.display.set_caption(f"{game_type} Chess Game{style_text}")
        
        # Initialize position history with starting position
        self.position_history = [self.board.fen().split(' ')[0]]
        
        # Load chess piece images
        self.piece_images = {}
        self.using_unicode = False
        
        self.square_size = self.screen_size // 8
        self.font = pygame.font.SysFont('Arial', 36)
        
        # Map chess piece symbols to image file names
        piece_map = {
            'P': 'w_pawn', 'N': 'w_knight', 'B': 'w_bishop', 'R': 'w_rook', 'Q': 'w_queen', 'K': 'w_king',
            'p': 'b_pawn', 'n': 'b_knight', 'b': 'b_bishop', 'r': 'b_rook', 'q': 'b_queen', 'k': 'b_king'
        }
        
        # Load all piece images directly using pygame
        try:
            import os
            
            for symbol, filename in piece_map.items():
                svg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'images', f'{filename}.svg')
                if os.path.exists(svg_path):
                    try:
                        # Try direct loading with pygame
                        image = pygame.image.load(svg_path)
                        # Scale the image to fit the square
                        image = pygame.transform.smoothscale(image, (self.square_size-10, self.square_size-10))
                        self.piece_images[symbol] = image
                    except Exception as e:
                        print(f"Warning: Could not load image {svg_path}: {e}")
                else:
                    print(f"Warning: Image file {svg_path} not found")
            
            # If no images were loaded, fall back to Unicode
            if not self.piece_images:
                self.using_unicode = True
                print("Warning: No chess piece images loaded, falling back to Unicode symbols")
        except Exception as e:
            self.using_unicode = True
            print(f"Warning: Error loading chess piece images: {e}. Using Unicode symbols instead.")
            
        # Print status for debugging
        if not self.using_unicode:
            print(f"Successfully loaded {len(self.piece_images)} chess piece images")
    
    def handle_mouse_click(self, pos):
        # Don't handle clicks if it's not the current player's turn
        if not self.player_turn and not self.two_player:
            return
        
        # Ensure click is within the board area
        if pos[1] >= self.screen_size:
            return
        
        # Convert screen position to board position
        col = pos[0] // self.square_size
        row = pos[1] // self.square_size
        square = chess.square(col, 7 - row)  # Chess uses 0,0 as bottom-left
        
        # Determine which color the current player is controlling
        current_color = chess.WHITE if self.player_turn else chess.BLACK
        
        # If no piece is selected, select one
        if self.selected_piece is None:
            piece = self.board.piece_at(square)
            if piece and piece.color == current_color:
                self.selected_piece = square
        else:
            # Try to make a move
            move = chess.Move(self.selected_piece, square)
            
            # Check for promotion
            piece = self.board.piece_at(self.selected_piece)
            if piece and piece.piece_type == chess.PAWN:
                if (piece.color == chess.WHITE and chess.square_rank(square) == 7) or \
                   (piece.color == chess.BLACK and chess.square_rank(square) == 0):
                    move = chess.Move(self.selected_piece, square, promotion=chess.QUEEN)
            
            if move in self.board.legal_moves:
                self.make_move(move)
                # Switch turns
                self.player_turn = not self.player_turn
            
            self.selected_piece = None
    
    def make_move(self, move, is_ai_move=False):
        # Display move notation in terminal
        from_square = chess.square_name(move.from_square)
        to_square = chess.square_name(move.to_square)
        piece = self.board.piece_at(move.from_square)
        piece_name = piece.symbol().upper() if piece.color == chess.WHITE else piece.symbol().lower()
        
        # Check if it's a capture
        capture = self.board.is_capture(move)
        capture_symbol = 'x' if capture else '-'
        
        # Print move in algebraic notation (only for important moves)
        if not is_ai_move or self.two_player:
            player = "White" if self.board.turn == chess.WHITE else "Black"
            # Only print significant moves (captures, checks, etc.)
            if capture or self.board.is_check():
                print(f"{player} moves: {piece_name} {from_square}{capture_symbol}{to_square}")
                if self.board.is_check():
                    print("Check!")
        
        # Make the move
        self.board.push(move)
        self.move_count += 1
        
        # Track position for repetition detection (only after move is made)
        board_fen = self.board.fen().split(' ')[0]  # Position only
        self.position_history.append(board_fen)
        
        # Check for threefold repetition (only after sufficient moves)
        if len(self.position_history) >= 6 and self.position_history.count(board_fen) >= 3:
            self.game_over = True
            print("Draw by threefold repetition!")
            return f"{piece_name} {from_square}{capture_symbol}{to_square}"
        
        # Check for 50-move rule
        if self.board.halfmove_clock >= 100:  # 50 moves per side
            self.game_over = True
            print("Draw by 50-move rule!")
            return f"{piece_name} {from_square}{capture_symbol}{to_square}"
        
        # Check for game over conditions
        if self.board.is_checkmate():
            self.game_over = True
            winner = "White" if not self.board.turn else "Black"
            if winner == "White":
                self.player1_score += 1
            else:
                self.player2_score += 1
            print(f"Checkmate! {winner} wins!")
        elif self.board.is_stalemate():
            self.game_over = True
            print("Stalemate! Draw!")
        elif self.board.is_insufficient_material():
            self.game_over = True
            print("Draw due to insufficient material!")
            
        # Return the move notation for potential UI display
        return f"{piece_name} {from_square}{capture_symbol}{to_square}"
    
    def draw_board(self):
        # Fill background
        self.screen.fill((50, 50, 50))
        
        # Draw the chess board
        for row in range(8):
            for col in range(8):
                color = (240, 217, 181) if (row + col) % 2 == 0 else (181, 136, 99)
                pygame.draw.rect(self.screen, color, 
                                (col * self.square_size, row * self.square_size, 
                                 self.square_size, self.square_size))
                
                # Draw pieces
                square = chess.square(col, 7 - row)
                piece = self.board.piece_at(square)
                if piece:
                    # Use loaded images if available and not using Unicode, otherwise fall back to Unicode symbols
                    if not self.using_unicode and piece.symbol() in self.piece_images:
                        img = self.piece_images[piece.symbol()]
                        img_rect = img.get_rect(center=(col * self.square_size + self.square_size // 2,
                                                       row * self.square_size + self.square_size // 2))
                        self.screen.blit(img, img_rect)
                    else:
                        # Fallback to Unicode symbols
                        unicode_symbols = {
                            'P': '♙', 'N': '♘', 'B': '♗', 'R': '♖', 'Q': '♕', 'K': '♔',
                            'p': '♟', 'n': '♞', 'b': '♝', 'r': '♜', 'q': '♛', 'k': '♚'
                        }
                        piece_symbol = piece.symbol()
                        unicode_symbol = unicode_symbols.get(piece_symbol, piece_symbol)
                        text_color = (0, 0, 0) if piece.color == chess.WHITE else (255, 255, 255)
                        text = self.font.render(unicode_symbol, True, text_color)
                        text_rect = text.get_rect(center=(col * self.square_size + self.square_size // 2,
                                                       row * self.square_size + self.square_size // 2))
                        self.screen.blit(text, text_rect)
        
        # Highlight selected piece and show possible moves in Casual play style
        if self.selected_piece is not None:
            col = chess.square_file(self.selected_piece)
            row = 7 - chess.square_rank(self.selected_piece)
            pygame.draw.rect(self.screen, (255, 255, 0, 128), 
                            (col * self.square_size, row * self.square_size, 
                             self.square_size, self.square_size), 4)
            
            # Show possible moves in Casual play style
            if not self.two_player and self.play_style == "Casual" and self.player_turn:
                for move in self.board.legal_moves:
                    if move.from_square == self.selected_piece:
                        to_col = chess.square_file(move.to_square)
                        to_row = 7 - chess.square_rank(move.to_square)  # Flip for display
                        # Draw a semi-transparent circle to indicate possible move
                        s = pygame.Surface((self.square_size, self.square_size), pygame.SRCALPHA)
                        pygame.draw.circle(s, (0, 255, 0, 128), (self.square_size // 2, self.square_size // 2), self.square_size // 4)
                        self.screen.blit(s, (to_col * self.square_size, to_row * self.square_size))
        
        # Highlight king in check
        if self.board.is_check():
            # Find the king position
            king_color = chess.WHITE if self.board.turn else chess.BLACK
            king_square = self.board.king(king_color)
            king_col = chess.square_file(king_square)
            king_row = 7 - chess.square_rank(king_square)  # Flip for display
            
            # Draw a red border around the king
            pygame.draw.rect(self.screen, (255, 0, 0), 
                           (king_col * self.square_size, king_row * self.square_size, 
                            self.square_size, self.square_size), 3)
            
            # Display "Check!" text
            check_text = self.font.render("Check!", True, (255, 0, 0))
            self.screen.blit(check_text, (self.screen_size // 2 - check_text.get_width() // 2, 10))
        
        # Draw game status
        status_text = ""
        if self.game_over:
            if self.board.is_checkmate():
                winner = "White" if not self.board.turn else "Black"
                status_text = f"{winner} wins by checkmate!"
            elif self.board.is_stalemate():
                status_text = "Draw by stalemate!"
            elif self.board.is_insufficient_material():
                status_text = "Draw by insufficient material!"
            elif hasattr(self, 'player1_time') and self.player1_time <= 0:
                status_text = "Black wins on time!"
            elif hasattr(self, 'player2_time') and self.player2_time <= 0:
                status_text = "White wins on time!"
        
        if status_text:
            status_surface = self.font.render(status_text, True, (255, 0, 0))
            self.screen.blit(status_surface, (self.screen_size // 2 - status_surface.get_width() // 2, 10))
        
        # Draw time control if enabled
        self.draw_time_control()
        # Draw game over message on screen
        if self.game_over:
            if hasattr(self, 'board') and hasattr(self.board, 'is_checkmate'):
                if self.board.is_checkmate():
                    winner = "White" if not self.board.turn else "Black"
                    message = f"Checkmate! {winner} Wins!"
                elif self.board.is_stalemate():
                    message = "Stalemate! Draw!"
                else:
                    message = "Game Over!"
            else:
                message = "Game Over!"
            
            # Draw semi-transparent background
            overlay = pygame.Surface((self.screen_size, 100))
            overlay.set_alpha(128)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 250))
            
            # Draw message
            game_over_surface = self.font.render(message, True, (255, 255, 255))
            text_width = game_over_surface.get_width()
            self.screen.blit(game_over_surface, ((self.screen_size - text_width) // 2, 280))
            
            # Draw scores
            score_text = f"Score - Player 1: {self.player1_score}  Player 2: {self.player2_score}"
            score_surface = self.small_font.render(score_text, True, (255, 255, 255))
            score_width = score_surface.get_width()
            self.screen.blit(score_surface, ((self.screen_size - score_width) // 2, 320))
    
    def get_valid_moves(self, position=None):
        return list(self.board.legal_moves)
    
    def evaluate_board(self):
        if self.board.is_checkmate():
            # If AI is checkmated (player wins)
            if self.board.turn == chess.BLACK:  # Assuming AI is black
                return -10000
            else:  # If player is checkmated (AI wins)
                return 10000
        
        if self.board.is_stalemate() or self.board.is_insufficient_material():
            return 0  # Draw
        
        # Simple material counting evaluation
        piece_values = {
            chess.PAWN: 1,
            chess.KNIGHT: 3,
            chess.BISHOP: 3,
            chess.ROOK: 5,
            chess.QUEEN: 9,
            chess.KING: 0  # King's value doesn't matter for material counting
        }
        
        score = 0
        for square in chess.SQUARES:
            piece = self.board.piece_at(square)
            if piece:
                value = piece_values[piece.piece_type]
                if piece.color == chess.WHITE:  # Assuming player is white
                    score -= value
                else:  # AI is black
                    score += value
        
        return score


class CheckersGame(GameBase):
    """Checkers game implementation"""
    
    def __init__(self, difficulty=3, use_ml=False, two_player=False, time_limit=None, play_style=None):
        super().__init__(difficulty, use_ml, two_player, time_limit, play_style)
        game_type = "Two-Player" if two_player else "AI"
        style_text = f" ({play_style})" if play_style and not two_player else ""
        pygame.display.set_caption(f"{game_type} Checkers Game{style_text}")
        
        # Initialize 8x8 board (0=empty, 1=player, 2=player king, 3=AI, 4=AI king)
        self.board = np.zeros((8, 8), dtype=int)
        self.setup_board()
        
        self.square_size = self.screen_size // 8
        self.piece_radius = self.square_size // 2 - 10
        
        # Game state
        self.selected_piece = None
        self.valid_moves = []  # List of valid moves for selected piece
        self.jump_moves = []   # List of jump moves (captures)
        self.must_jump = False # Flag to indicate if a jump is mandatory
    
    def setup_board(self):
        # Set up the initial board state
        for row in range(8):
            for col in range(8):
                # Only use black squares
                if (row + col) % 2 == 1:
                    if row < 3:
                        # AI pieces (Blue)
                        self.board[row, col] = 3
                    elif row > 4:
                        # Player pieces (Red)
                        self.board[row, col] = 1
                    else:
                        # Empty squares
                        self.board[row, col] = 0
        
        # Initialize must_jump flag to False
        self.must_jump = False
    
    def handle_mouse_click(self, pos):
        # Don't handle clicks if it's not the current player's turn
        if not self.player_turn and not self.two_player:
            return
        
        # Ensure click is within the board area
        if pos[1] >= self.screen_size:
            return
        
        # Convert screen position to board position
        col = pos[0] // self.square_size
        row = pos[1] // self.square_size
        
        # Determine which pieces the current player is controlling
        current_pieces = [1, 2] if self.player_turn else [3, 4]  # Player pieces or AI pieces
        
        # If no piece is selected, select one
        if self.selected_piece is None:
            if self.board[row, col] in current_pieces:  # Current player's pieces
                self.selected_piece = (row, col)
                self.valid_moves = self.get_valid_moves((row, col))
                self.jump_moves = [move for move in self.valid_moves if abs(move[0] - row) > 1]
                
                # If there are jump moves, only allow those
                if self.jump_moves and self.must_jump:
                    self.valid_moves = self.jump_moves
                
                # Debug output
                print(f"Selected piece at {row},{col} with {len(self.valid_moves)} valid moves")
                if self.valid_moves:
                    print(f"Valid moves: {self.valid_moves}")
        else:
            # If clicking on the same piece, deselect it
            if (row, col) == self.selected_piece:
                self.selected_piece = None
                self.valid_moves = []
                return
                
            # Try to make a move
            if (row, col) in self.valid_moves:
                self.make_move(self.selected_piece, (row, col))
                
                # After player's move, check if game is over before AI moves
                if not self.game_over and not self.player_turn and not self.two_player:
                    # Schedule AI move with a slight delay for better user experience
                    pygame.time.set_timer(pygame.USEREVENT, 500)  # 500ms delay
            else:
                # If clicking on another of player's pieces, select that one instead
                if self.board[row, col] in current_pieces:
                    self.selected_piece = (row, col)
                    self.valid_moves = self.get_valid_moves((row, col))
                    self.jump_moves = [move for move in self.valid_moves if abs(move[0] - row) > 1]
                    
                    # If there are jump moves, only allow those
                    if self.jump_moves and self.must_jump:
                        self.valid_moves = self.jump_moves
                    return
            
            # Clear selection if move was made or clicked on empty/opponent square
            self.selected_piece = None
            self.valid_moves = []
    
    def make_move(self, from_pos, to_pos, is_ai_move=False):
        """Make a move on the board"""
        if self.game_over:
            return False
            
        # Convert positions to board coordinates
        from_row, from_col = from_pos
        to_row, to_col = to_pos
        
        # Check if the move is valid
        valid_moves = self.get_valid_moves(from_pos)
        if (to_row, to_col) not in valid_moves:
            return False
            
        # Make the move
        piece = self.board[from_row][from_col]
        self.board[from_row][from_col] = 0
        self.board[to_row][to_col] = piece
        
        # Check for captures
        if abs(from_row - to_row) == 2:  # Jump move
            jumped_row = (from_row + to_row) // 2
            jumped_col = (from_col + to_col) // 2
            self.board[jumped_row][jumped_col] = 0
            
            # Check for additional jumps
            self.valid_moves = self.get_valid_moves((to_row, to_col))
            self.jump_moves = [move for move in self.valid_moves if abs(move[0] - to_row) == 2]
            
            if self.jump_moves and not is_ai_move:
                # Player must continue jumping with the same piece
                self.selected_piece = (to_row, to_col)
                self.must_jump = True
                return True
        
        # Check for promotion to king
        if (piece == 1 and to_row == 0) or (piece == 3 and to_row == 7):
            self.board[to_row][to_col] += 1  # Promote to king
        
        # Switch turns if no more jumps are available
        if not self.must_jump or is_ai_move:
            self.player_turn = not self.player_turn
            self.selected_piece = None
            self.valid_moves = []
            self.jump_moves = []
            self.must_jump = False
            
            # Check for game over
            self.game_over = self.is_game_over()
            
            # Schedule AI move if it's AI's turn
            if not self.two_player and not self.player_turn and not self.game_over:
                # Small delay before AI makes a move
                pygame.time.set_timer(pygame.USEREVENT, 500)  # 500ms delay
        
        return True
    
    def is_game_over(self):
        """Check if the game is over"""
        # Check if either player has no pieces left
        player_pieces = np.sum((self.board == 1) | (self.board == 2))
        ai_pieces = np.sum((self.board == 3) | (self.board == 4))
        
        if player_pieces == 0 or ai_pieces == 0:
            return True
            
        # Check if current player has any valid moves
        current_player = 1 if self.player_turn else 3
        has_valid_move = False
        
        for row in range(8):
            for col in range(8):
                piece = self.board[row][col]
                if piece == current_player or piece == current_player + 1:  # Include kings
                    if self.get_valid_moves((row, col)):
                        has_valid_move = True
                        break
            if has_valid_move:
                break
                
        return not has_valid_move
    
    def make_ai_move(self):
        """Make a move for the AI player using the Minimax algorithm"""
        if self.game_over or not hasattr(self, 'ai') or not self.ai:
            return
        
        try:
            # Add a small delay for better UX
            pygame.time.delay(300)
            
            # Get the best move from the AI
            best_move = self.ai.get_best_move()
            
            if best_move and len(best_move) == 2:
                from_pos, to_pos = best_move
                # Validate the move before making it
                valid_moves = self.get_valid_moves(from_pos)
                if to_pos in valid_moves:
                    self.make_move(from_pos, to_pos, is_ai_move=True)
                    # Check for game over after AI move
                    if not self.get_valid_moves():
                        self.game_over = True
                    return
            
            # Fallback to random move if AI returns invalid move or no move
            self._make_random_ai_move()
            
        except Exception as e:
            print(f"Error in AI move: {e}")
            # Fallback to random move on error
            self._make_random_ai_move()
    def _make_random_ai_move(self):
        """Make a random valid move for the AI (fallback method)"""
        try:
            # Small delay for better UX
            pygame.time.delay(200)
            
            # Get all possible moves for AI pieces
            ai_pieces = []
            for row in range(8):
                for col in range(8):
                    piece = self.board[row][col]
                    if piece in [3, 4]:  # AI pieces (normal and king)
                        moves = self.get_valid_moves((row, col))
                        if moves:
                            ai_pieces.append(((row, col), moves))
            
            if not ai_pieces:
                self.game_over = True
                return
                
            # Sort moves to prioritize captures
            capture_moves = []
            regular_moves = []
            
            for piece_pos, moves in ai_pieces:
                for move in moves:
                    # Check if it's a capture move (jump)
                    if abs(move[0] - piece_pos[0]) == 2:
                        capture_moves.append((piece_pos, move))
                    else:
                        regular_moves.append((piece_pos, move))
            
            # Prefer capture moves if available
            moves_to_use = capture_moves if capture_moves else regular_moves
            
            if not moves_to_use:
                self.game_over = True
                return
                
            # Choose a random move from the available moves
            piece_pos, move = random.choice(moves_to_use)
            
            # Make the move
            self.make_move(piece_pos, move, is_ai_move=True)
            
            # Check for game over after AI move
            if not self.two_player and not self.player_turn and not self.game_over:
                # Schedule next AI move if needed
                pygame.time.set_timer(pygame.USEREVENT, 500)  # 500ms delay
                
        except Exception as e:
            print(f"Error in random AI move: {e}")
            self.game_over = True
    
    def draw_board(self):
        # Fill background
        self.screen.fill((50, 50, 50))
        
        # Draw the checkers board
        for row in range(8):
            for col in range(8):
                color = (255, 255, 255) if (row + col) % 2 == 0 else (0, 0, 0)
                pygame.draw.rect(self.screen, color, 
                                (col * self.square_size, row * self.square_size, 
                                 self.square_size, self.square_size))
                
                # Draw pieces
                if self.board[row, col] > 0:
                    center_x = col * self.square_size + self.square_size // 2
                    center_y = row * self.square_size + self.square_size // 2
                    
                    if self.board[row, col] in [1, 2]:  # Player/White pieces
                        color = (255, 0, 0)  # Red
                    else:  # AI/Black pieces
                        color = (0, 0, 255)  # Blue
                    
                    pygame.draw.circle(self.screen, color, (center_x, center_y), self.piece_radius)
                    
                    # Draw king indicator
                    if self.board[row, col] in [2, 4]:  # King pieces
                        pygame.draw.circle(self.screen, (255, 255, 0), 
                                          (center_x, center_y), self.piece_radius // 2)
        
        # Highlight selected piece
        if self.selected_piece is not None:
            row, col = self.selected_piece
            pygame.draw.rect(self.screen, (0, 255, 0), 
                            (col * self.square_size, row * self.square_size, 
                             self.square_size, self.square_size), 4)
            
            # Highlight valid moves
            for move_row, move_col in self.valid_moves:
                # Always show valid moves with semi-transparent green circles
                s = pygame.Surface((self.square_size, self.square_size), pygame.SRCALPHA)
                pygame.draw.circle(s, (0, 255, 0, 128), 
                                 (self.square_size // 2, self.square_size // 2), 
                                 self.square_size // 4)
                self.screen.blit(s, (move_col * self.square_size, move_row * self.square_size))
                
                # Add a border for better visibility
                pygame.draw.rect(self.screen, (0, 255, 0), 
                                (move_col * self.square_size, move_row * self.square_size, 
                                 self.square_size, self.square_size), 2)
        
        # Draw game status
        status_text = ""
        if self.game_over:
            player1_pieces = np.isin(self.board, [1, 2])
            player2_pieces = np.isin(self.board, [3, 4])
            
            if not np.any(player1_pieces):
                status_text = "Blue wins!"
            elif not np.any(player2_pieces):
                status_text = "Red wins!"
            elif hasattr(self, 'player1_time') and self.player1_time <= 0:
                status_text = "Blue wins on time!"
            elif hasattr(self, 'player2_time') and self.player2_time <= 0:
                status_text = "Red wins on time!"
            else:
                # Check if current player actually has no valid moves
                current_player_moves = self.get_valid_moves()
                if not current_player_moves:
                    if self.player_turn:
                        status_text = "Blue wins! Red has no valid moves."
                    else:
                        status_text = "Red wins! Blue has no valid moves."
        
        if status_text:
            status_surface = self.font.render(status_text, True, (255, 0, 0))
            self.screen.blit(status_surface, (self.screen_size // 2 - status_surface.get_width() // 2, 10))
        
        # Draw time control if enabled
        self.draw_time_control()
        # Draw game over message on screen
        if self.game_over:
            if hasattr(self, 'board') and hasattr(self.board, 'is_checkmate'):
                if self.board.is_checkmate():
                    winner = "White" if not self.board.turn else "Black"
                    message = f"Checkmate! {winner} Wins!"
                elif self.board.is_stalemate():
                    message = "Stalemate! Draw!"
                else:
                    message = "Game Over!"
            else:
                message = "Game Over!"
            
            # Draw semi-transparent background
            overlay = pygame.Surface((self.screen_size, 100))
            overlay.set_alpha(128)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 250))
            
            # Draw message
            game_over_surface = self.font.render(message, True, (255, 255, 255))
            text_width = game_over_surface.get_width()
            self.screen.blit(game_over_surface, ((self.screen_size - text_width) // 2, 280))
            
            # Draw scores
            score_text = f"Score - Player 1: {self.player1_score}  Player 2: {self.player2_score}"
            score_surface = self.small_font.render(score_text, True, (255, 255, 255))
            score_width = score_surface.get_width()
            self.screen.blit(score_surface, ((self.screen_size - score_width) // 2, 320))
    
    def get_valid_moves(self, position=None):
        if position is None:
            # Get all valid moves for current player
            all_moves = []
            for row in range(8):
                for col in range(8):
                    if self.player_turn and self.board[row, col] in [1, 2]:
                        moves = self._get_piece_moves((row, col))
                        all_moves.extend([((row, col), move) for move in moves])
                    elif not self.player_turn and self.board[row, col] in [3, 4]:
                        moves = self._get_piece_moves((row, col))
                        all_moves.extend([((row, col), move) for move in moves])
            return all_moves
        else:
            return self._get_piece_moves(position)
    
    def _get_piece_moves(self, position):
        row, col = position
        piece = self.board[row, col]
        moves = []
        jumps = []
        
        # Direction of movement (player pieces move up, AI pieces move down)
        directions = []
        if piece in [1, 3]:  # Regular pieces
            if piece == 1:  # Player piece (Red, moves up)
                directions = [(-1, -1), (-1, 1)]
            else:  # AI piece (Blue, moves down)
                directions = [(1, -1), (1, 1)]
        else:  # King pieces (can move in all directions)
            directions = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
        
        # Check for regular moves
        for dr, dc in directions:
            new_row, new_col = row + dr, col + dc
            if 0 <= new_row < 8 and 0 <= new_col < 8 and self.board[new_row, new_col] == 0:
                moves.append((new_row, new_col))
        
        # Check for jumps (captures)
        for dr, dc in directions:
            new_row, new_col = row + dr * 2, col + dc * 2
            if 0 <= new_row < 8 and 0 <= new_col < 8 and self.board[new_row, new_col] == 0:
                # Check if there's an opponent's piece to jump over
                jump_row, jump_col = row + dr, col + dc
                if self.player_turn and self.board[jump_row, jump_col] in [3, 4]:
                    jumps.append((new_row, new_col))
                elif not self.player_turn and self.board[jump_row, jump_col] in [1, 2]:
                    jumps.append((new_row, new_col))
        
        # Check if any jumps are available for the current player
        all_jumps_available = []
        if self.player_turn:
            # Check all player pieces for jumps
            for r in range(8):
                for c in range(8):
                    if self.board[r, c] in [1, 2]:  # Player pieces
                        piece_jumps = []
                        # Check all directions for jumps
                        piece_dirs = [(-1, -1), (-1, 1), (1, -1), (1, 1)] if self.board[r, c] == 2 else [(-1, -1), (-1, 1)]
                        for dr, dc in piece_dirs:
                            jr, jc = r + dr * 2, c + dc * 2
                            if 0 <= jr < 8 and 0 <= jc < 8 and self.board[jr, jc] == 0:
                                # Check if there's an opponent's piece to jump over
                                jump_r, jump_c = r + dr, c + dc
                                if self.board[jump_r, jump_c] in [3, 4]:
                                    piece_jumps.append((jr, jc))
                        if piece_jumps:
                            all_jumps_available.append(((r, c), piece_jumps))
        else:
            # Check all AI pieces for jumps
            for r in range(8):
                for c in range(8):
                    if self.board[r, c] in [3, 4]:  # AI pieces
                        piece_jumps = []
                        # Check all directions for jumps
                        piece_dirs = [(-1, -1), (-1, 1), (1, -1), (1, 1)] if self.board[r, c] == 4 else [(1, -1), (1, 1)]
                        for dr, dc in piece_dirs:
                            jr, jc = r + dr * 2, c + dc * 2
                            if 0 <= jr < 8 and 0 <= jc < 8 and self.board[jr, jc] == 0:
                                # Check if there's an opponent's piece to jump over
                                jump_r, jump_c = r + dr, c + dc
                                if self.board[jump_r, jump_c] in [1, 2]:
                                    piece_jumps.append((jr, jc))
                        if piece_jumps:
                            all_jumps_available.append(((r, c), piece_jumps))
        
        # Set the must_jump flag based on whether any jumps are available
        self.must_jump = len(all_jumps_available) > 0
        
        # If there are jumps for this piece, they are mandatory
        if jumps:
            return jumps
        # If there are jumps available for any piece, this piece can't move unless it can jump
        elif self.must_jump:
            return []
        # Otherwise, return regular moves
        return moves
    
    def evaluate_board(self):
        # Count pieces with different weights
        player_pieces = np.sum(self.board == 1)
        player_kings = np.sum(self.board == 2) * 2  # Kings are worth more
        ai_pieces = np.sum(self.board == 3)
        ai_kings = np.sum(self.board == 4) * 2
        
        # Positive score favors AI, negative favors player
        return (ai_pieces + ai_kings) - (player_pieces + player_kings)