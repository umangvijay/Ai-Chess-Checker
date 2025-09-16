#!/usr/bin/env python3
"""
AI Chess/Checkers Game

A game that implements chess or checkers with an AI opponent using Minimax algorithm
with Alpha-Beta pruning and machine learning capabilities.
"""

import argparse
import pygame
from game_engine import ChessGame, CheckersGame
from menu import SettingsMenu

def main():
    parser = argparse.ArgumentParser(description='AI Chess/Checkers Game')
    parser.add_argument('--game', type=str, choices=['chess', 'checkers'], default=None,
                        help='Game type: chess or checkers')
    parser.add_argument('--mode', type=str, choices=['single', 'two_player'], default=None,
                        help='Game mode: single player vs AI or two player')
    parser.add_argument('--difficulty', type=int, choices=[1, 2, 3, 4, 5], default=None,
                        help='AI difficulty level (1-5) for single player mode')
    parser.add_argument('--play-style', type=str, choices=['Beginner', 'Casual', 'Intermediate', 'Advanced', 'Expert'], default=None,
                        help='AI play style for single player mode')
    parser.add_argument('--time-control', type=str, choices=['none', 'blitz', 'rapid', 'classical', 'esports', 'custom'], default=None,
                        help='Time control: none, blitz (5 min), rapid (10 min), classical (30 min), esports (3 min), or custom')
    parser.add_argument('--custom-time', type=int, default=10,
                        help='Custom time limit in minutes (used with --time-control custom)')
    parser.add_argument('--use-ml', action='store_true',
                        help='Use machine learning evaluation function for AI')
    parser.add_argument('--skip-menu', action='store_true',
                        help='Skip the settings menu and use command line arguments')
    
    args = parser.parse_args()
    
    # If skip-menu is not set or any required argument is missing, show the settings menu
    if not args.skip_menu or args.game is None:
        menu = SettingsMenu()
        settings = menu.run()
        if settings:
            # Use settings from the menu
            args.game = settings['game']
            args.mode = settings['mode']
            args.difficulty = settings['difficulty']
            args.time_control = settings['time_control']
            args.use_ml = settings['use_ml']
            play_style = settings['play_style']
            # Clean up pygame after menu
            pygame.quit()
        else:
            # User closed the menu without starting a game
            pygame.quit()
            return
    
    # If skip-menu is set and all required arguments are provided, use command line arguments
    # Get play style from command line if provided
    if args.skip_menu:
        play_style = args.play_style
    # Set time limits based on time control option
    time_limits = {
        'none': None,
        'blitz': 5 * 60,  # 5 minutes in seconds
        'rapid': 10 * 60,  # 10 minutes in seconds
        'classical': 30 * 60,  # 30 minutes in seconds
        'esports': 3 * 60,  # 3 minutes in seconds
        'custom': None  # Will be set based on custom_time setting
    }
    
    # Set default time control if not provided
    if args.time_control is None:
        args.time_control = 'none'
    
    # Handle custom time control
    if args.time_control == 'custom':
        if hasattr(args, 'custom_time') and args.custom_time:
            time_limit = getattr(args, 'custom_time') * 60  # Convert minutes to seconds
        elif 'settings' in locals() and 'custom_time' in settings:
            time_limit = settings['custom_time'] * 60  # Convert minutes to seconds
        else:
            time_limit = 10 * 60  # Default 10 minutes
    else:
        time_limit = time_limits[args.time_control]
    
    # Initialize the appropriate game
    if args.game == 'chess':
        game = ChessGame(difficulty=args.difficulty, use_ml=args.use_ml, 
                        two_player=(args.mode == 'two_player'), time_limit=time_limit,
                        play_style=play_style if 'play_style' in locals() else None)
    else:
        game = CheckersGame(difficulty=args.difficulty, use_ml=args.use_ml, 
                          two_player=(args.mode == 'two_player'), time_limit=time_limit,
                          play_style=play_style if 'play_style' in locals() else None)
    
    # Start the game
    game.run()

if __name__ == "__main__":
    main()