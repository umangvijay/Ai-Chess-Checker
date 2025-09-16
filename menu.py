#!/usr/bin/env python3
"""
Game Settings Menu for AI Chess/Checkers Game

Provides a graphical menu for selecting game options before starting the game.
"""

import pygame
import sys
from game_engine import ChessGame, CheckersGame

class SettingsMenu:
    """Game settings menu for selecting options before starting the game"""
    
    def __init__(self):
        # Initialize pygame
        pygame.init()
        self.screen_size = 800
        self.screen = pygame.display.set_mode((self.screen_size, self.screen_size))
        pygame.display.set_caption("AI Chess/Checkers - Game Settings")
        
        # Fonts
        self.title_font = pygame.font.SysFont('Arial', 48, bold=True)
        self.heading_font = pygame.font.SysFont('Arial', 36, bold=True)
        self.font = pygame.font.SysFont('Arial', 24)
        
        # Colors
        self.bg_color = (40, 40, 50)  # Darker background
        self.text_color = (255, 255, 255)
        self.button_color = (70, 70, 90)  # Darker button color
        self.button_hover_color = (100, 100, 120)  # Lighter hover
        self.button_text_color = (255, 255, 255)
        self.selected_color = (0, 200, 100)  # Brighter selected color
        self.section_color = (60, 60, 70)  # Section background color
        
        # Game settings
        self.game_type = 'chess'  # Default game type
        
        # Settings
        self.settings = {
            'game': 'chess',  # chess or checkers
            'mode': 'single',  # single or two_player
            'difficulty': 3,  # 1-5
            'play_style': 'Intermediate',  # Beginner, Casual, Intermediate, Advanced, Expert
            'time_control': 'none',  # none, blitz, rapid, classical, esports, custom
            'custom_time': 10,  # custom time in minutes
            'use_ml': False,  # True or False
            'rules': 'standard'  # standard, casual, competitive
        }
        
        # Buttons
        self.buttons = []
        self.create_buttons()
    
    def create_buttons(self):
        """Create all menu buttons"""
        # Game type selection
        self.buttons.append({
            'rect': pygame.Rect(100, 150, 250, 50),
            'text': '♟️ Chess',
            'action': lambda: self.set_setting('game', 'chess'),
            'selected': True,
            'group': 'game',
            'value': 'chess',
            'type': 'radio'
        })
        self.buttons.append({
            'rect': pygame.Rect(450, 150, 250, 50),
            'text': '⚫ Checkers',
            'action': lambda: self.set_setting('game', 'checkers'),
            'selected': False,
            'group': 'game',
            'value': 'checkers',
            'type': 'radio'
        })
        
        # Game mode selection
        self.buttons.append({
            'rect': pygame.Rect(100, 250, 250, 50),
            'text': 'Single Player',
            'action': lambda: self.set_setting('mode', 'single'),
            'selected': True,
            'group': 'mode',
            'value': 'single',
            'type': 'radio'
        })
        self.buttons.append({
            'rect': pygame.Rect(450, 250, 250, 50),
            'text': 'Two Players',
            'action': lambda: self.set_setting('mode', 'two_player'),
            'selected': False,
            'group': 'mode',
            'value': 'two_player',
            'type': 'radio'
        })
        
        # AI Difficulty/Play Style
        styles = [
            ('Beginner', 1, 'Beginner'),
            ('Casual', 2, 'Casual'),
            ('Intermediate', 3, 'Intermediate'),
            ('Advanced', 4, 'Advanced'),
            ('Expert', 5, 'Expert')
        ]
        
        for i, (text, difficulty, style) in enumerate(styles):
            self.buttons.append({
                'rect': pygame.Rect(100 + i * 140, 350, 130, 50),
                'text': text,
                'action': lambda d=difficulty, s=style: self.set_ai_style(d, s),
                'selected': (i == 2),  # Default to Intermediate
                'group': 'play_style',
                'value': style,
                'type': 'radio'
            })
        
        # Time Control Selection
        time_controls = [
            ('No Time', 'none'),
            ('Blitz (5m)', 'blitz'),
            ('Rapid (10m)', 'rapid'),
            ('Classical (30m)', 'classical'),
            ('Esports (3m)', 'esports'),
            ('Custom', 'custom')
        ]
        
        for i, (text, control) in enumerate(time_controls):
            self.buttons.append({
                'rect': pygame.Rect(50 + i * 120, 420, 110, 40),
                'text': text,
                'action': lambda c=control: self.set_setting('time_control', c),
                'selected': (control == 'none'),  # Default to no time
                'group': 'time_control',
                'value': control,
                'type': 'radio'
            })
        
        # Custom Time Input (only visible when custom is selected)
        self.buttons.append({
            'rect': pygame.Rect(300, 470, 200, 30),
            'text': f'Custom: {self.settings["custom_time"]} min',
            'action': self.adjust_custom_time,
            'selected': False,
            'type': 'custom_time',
            'visible': False  # Initially hidden
        })
        
        # Start Game Button
        self.buttons.append({
            'rect': pygame.Rect(300, 520, 200, 60),
            'text': 'Start Game',
            'action': self.start_game,
            'selected': False,
            'type': 'button'
        })
    
    def start_game(self):
        """Start the game with current settings"""
        # Don't quit pygame here - let the main script handle it
        return self.settings
    
    def set_setting(self, key, value):
        """Update a setting"""
        self.settings[key] = value
        if key == 'game':
            self.game_type = value
        elif key == 'time_control':
            # Show/hide custom time button based on selection
            for button in self.buttons:
                if button.get('type') == 'custom_time':
                    button['visible'] = (value == 'custom')
        
        # Update button selected states for radio buttons
        for button in self.buttons:
            if button.get('group') == key and button.get('type') == 'radio':
                button['selected'] = (button.get('value') == value)
    
    def adjust_custom_time(self):
        """Adjust custom time setting"""
        # Cycle through common time values
        time_options = [1, 3, 5, 10, 15, 20, 30, 45, 60, 90]
        current_time = self.settings['custom_time']
        try:
            current_index = time_options.index(current_time)
            next_index = (current_index + 1) % len(time_options)
            self.settings['custom_time'] = time_options[next_index]
        except ValueError:
            self.settings['custom_time'] = time_options[0]
        
        # Update button text
        for button in self.buttons:
            if button.get('type') == 'custom_time':
                button['text'] = f'Custom: {self.settings["custom_time"]} min'
    
    def set_ai_style(self, difficulty, style):
        """Set both difficulty level and play style"""
        self.settings['difficulty'] = difficulty
        self.settings['play_style'] = style
        # Print for debugging
        print(f"AI Style set to: {style}, Difficulty: {difficulty}")
        
        # Update button colors
        for button in self.buttons:
            if button['type'] == 'radio' and button['group'] == 'play_style':
                button['selected'] = (button['text'] == style)
        return None
    
    def toggle_setting(self, setting):
        """Toggle a boolean setting"""
        self.settings[setting] = not self.settings[setting]
    
    def run(self):
        """Run the settings menu and return the selected settings"""
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    return None
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # Left click
                        mouse_pos = event.pos
                        for button in self.buttons:
                            if button.get('visible', True) and button['rect'].collidepoint(mouse_pos):
                                if 'action' in button:
                                    result = button['action']()
                                    if result is not None:
                                        return result
                                elif 'group' in button and 'value' in button:
                                    self.set_setting(button['group'], button['value'])
                                elif 'setting' in button:
                                    self.toggle_setting(button['setting'])
            
            # Draw everything
            self.screen.fill(self.bg_color)
            
            # Draw title
            title_text = self.title_font.render("AI Chess/Checkers", True, self.text_color)
            title_rect = title_text.get_rect(center=(self.screen_size // 2, 50))
            self.screen.blit(title_text, title_rect)
            
            # Draw buttons
            for button in self.buttons:
                # Skip invisible buttons
                if not button.get('visible', True):
                    continue
                    
                color = self.button_hover_color if button['rect'].collidepoint(pygame.mouse.get_pos()) else self.button_color
                if button.get('selected', False):
                    color = self.selected_color
                
                pygame.draw.rect(self.screen, color, button['rect'])
                pygame.draw.rect(self.screen, self.text_color, button['rect'], 2)
                
                text = self.font.render(button['text'], True, self.button_text_color)
                text_rect = text.get_rect(center=button['rect'].center)
                self.screen.blit(text, text_rect)
            
            pygame.display.flip()
        
        return None

def main():
    """Main function to run the settings menu"""
    menu = SettingsMenu()
    menu.run()

if __name__ == "__main__":
    main()
