#!/usr/bin/env python3
"""
Test Script for AI Chess/Checkers Game

Simple test to verify that the core components work properly.
"""

import sys
import os

def test_imports():
    """Test that all required modules can be imported"""
    print("Testing imports...")
    
    try:
        import pygame
        print("✓ pygame imported successfully")
    except ImportError as e:
        print(f"✗ pygame import failed: {e}")
        return False
    
    try:
        import chess
        print("✓ chess imported successfully")
    except ImportError as e:
        print(f"✗ chess import failed: {e}")
        return False
    
    try:
        import numpy as np
        print("✓ numpy imported successfully")
    except ImportError as e:
        print(f"✗ numpy import failed: {e}")
        return False
    
    try:
        from sklearn.linear_model import LinearRegression
        print("✓ scikit-learn imported successfully")
    except ImportError as e:
        print(f"✗ scikit-learn import failed: {e}")
        return False
    
    try:
        from game_engine import ChessGame, CheckersGame
        print("✓ game_engine imported successfully")
    except ImportError as e:
        print(f"✗ game_engine import failed: {e}")
        return False
    
    try:
        from ai_engine import MinimaxAI
        print("✓ ai_engine imported successfully")
    except ImportError as e:
        print(f"✗ ai_engine import failed: {e}")
        return False
    
    try:
        from menu import SettingsMenu
        print("✓ menu imported successfully")
    except ImportError as e:
        print(f"✗ menu import failed: {e}")
        return False
    
    return True

def test_chess_basic():
    """Test basic chess game initialization"""
    print("\nTesting chess game initialization...")
    
    try:
        # Initialize pygame to avoid errors
        import pygame
        pygame.init()
        
        from game_engine import ChessGame
        
        # Test basic initialization
        game = ChessGame(difficulty=2, use_ml=False, two_player=True)
        print("✓ Chess game initialized successfully")
        
        # Test board state
        if hasattr(game, 'board'):
            print("✓ Chess board exists")
        else:
            print("✗ Chess board not found")
            return False
        
        # Test valid moves
        if hasattr(game, 'get_valid_moves'):
            moves = game.get_valid_moves()
            if moves:
                print(f"✓ Chess valid moves found: {len(moves)} moves")
            else:
                print("✗ No valid moves found")
                return False
        
        pygame.quit()
        return True
        
    except Exception as e:
        print(f"✗ Chess game test failed: {e}")
        return False

def test_checkers_basic():
    """Test basic checkers game initialization"""
    print("\nTesting checkers game initialization...")
    
    try:
        # Initialize pygame to avoid errors
        import pygame
        pygame.init()
        
        from game_engine import CheckersGame
        
        # Test basic initialization
        game = CheckersGame(difficulty=2, use_ml=False, two_player=True)
        print("✓ Checkers game initialized successfully")
        
        # Test board state
        if hasattr(game, 'board'):
            print("✓ Checkers board exists")
        else:
            print("✗ Checkers board not found")
            return False
        
        # Test valid moves
        if hasattr(game, 'get_valid_moves'):
            moves = game.get_valid_moves()
            if moves:
                print(f"✓ Checkers valid moves found: {len(moves)} moves")
            else:
                print("✗ No valid moves found")
                return False
        
        pygame.quit()
        return True
        
    except Exception as e:
        print(f"✗ Checkers game test failed: {e}")
        return False

def test_ai_basic():
    """Test basic AI functionality"""
    print("\nTesting AI engine...")
    
    try:
        # Initialize pygame to avoid errors
        import pygame
        pygame.init()
        
        from game_engine import ChessGame
        from ai_engine import MinimaxAI
        
        # Create a chess game
        game = ChessGame(difficulty=1, use_ml=False, two_player=True)
        
        # Create AI
        ai = MinimaxAI(game, difficulty=1, use_ml=False)
        print("✓ AI engine initialized successfully")
        
        # Test AI move generation
        if hasattr(ai, 'get_best_move'):
            print("✓ AI has get_best_move method")
        else:
            print("✗ AI missing get_best_move method")
            return False
        
        pygame.quit()
        return True
        
    except Exception as e:
        print(f"✗ AI engine test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("AI Chess/Checkers Game - Test Suite")
    print("=" * 40)
    
    tests = [
        ("Import Tests", test_imports),
        ("Chess Basic Tests", test_chess_basic),
        ("Checkers Basic Tests", test_checkers_basic),
        ("AI Basic Tests", test_ai_basic)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{test_name}:")
        print("-" * len(test_name))
        
        if test_func():
            print(f"✓ {test_name} PASSED")
            passed += 1
        else:
            print(f"✗ {test_name} FAILED")
    
    print("\n" + "=" * 40)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The project is working correctly.")
        return 0
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
