#!/usr/bin/env python3
"""
Demo Script for AI Chess/Checkers Game

This script demonstrates the different ways to run the game and its features.
"""

import subprocess
import sys
import os
import time

def run_command(cmd, description):
    """Run a command and display its description"""
    print(f"\n{'='*50}")
    print(f"Demo: {description}")
    print(f"Command: {cmd}")
    print(f"{'='*50}")
    
    # Ask user if they want to run this demo
    response = input("Run this demo? (y/n/q to quit): ").lower().strip()
    
    if response == 'q':
        return False
    elif response == 'y':
        print("Starting demo in 3 seconds... (Press Ctrl+C to stop)")
        try:
            time.sleep(3)
            subprocess.run(cmd, shell=True, timeout=10)
        except subprocess.TimeoutExpired:
            print("Demo timeout reached - stopping demo")
        except KeyboardInterrupt:
            print("Demo interrupted by user")
        except Exception as e:
            print(f"Demo error: {e}")
    
    return True

def main():
    """Run the demo"""
    print("AI Chess/Checkers Game - Interactive Demo")
    print("This demo will show you how to run the game in different modes.")
    print("Each demo will run for 10 seconds or until you press Ctrl+C")
    
    demos = [
        ("python main.py", "Interactive Menu (GUI)"),
        ("python main.py --skip-menu --game chess --mode single --difficulty 1", "Chess vs AI (Easy)"),
        ("python main.py --skip-menu --game checkers --mode single --difficulty 3", "Checkers vs AI (Medium)"),
        ("python main.py --skip-menu --game chess --mode two_player", "Two-Player Chess"),
        ("python ml_trainer.py --game chess", "ML Training Demo"),
        ("python test_game.py", "Run Test Suite"),
    ]
    
    for cmd, description in demos:
        if not run_command(cmd, description):
            break
    
    print("\n" + "="*50)
    print("Demo completed!")
    print("You can now run any of these commands manually to play the game.")
    print("="*50)

if __name__ == "__main__":
    main()
