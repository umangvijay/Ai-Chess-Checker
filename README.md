# AI Chess/Checkers Game

**[Live demo · Explore minimax and alpha-beta pruning](https://umangvijay.github.io/ml-Projects/showcase/minimax/)**

Adjust four hypothetical reply scores and see which move the search would choose. Launch the Pygame application below for full gameplay.

A Python implementation of Chess and Checkers games with an AI opponent using the Minimax algorithm with Alpha-Beta pruning. The project also includes machine learning capabilities to train the evaluation function based on past game data.

## Features

- Play Chess or Checkers against an AI opponent
- Adjustable AI difficulty levels
- Minimax algorithm with Alpha-Beta pruning for efficient AI decision making
- Optional machine learning-based board evaluation
- Pygame settings menu, local two-player matches and optional clocks

## Requirements

- Python 3.7+
- Required libraries: python-chess, NumPy, scikit-learn, Pygame

## Installation

1. Clone or download this repository
2. Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

**Note**: If you encounter import errors, try installing packages individually:
```bash
python -m pip install pygame python-chess numpy scikit-learn
```

## Usage

### Playing a Game

Run `python main.py` to choose settings in the Pygame menu. To launch directly, pass **both** `--skip-menu` and `--game`. Without them, the settings menu opens and can replace your command-line choices.

```bash
# Single-player chess against the search engine
python main.py --skip-menu --game chess --mode single --difficulty 3

# Local checkers with five minutes per player
python main.py --skip-menu --game checkers --mode two_player --time-control blitz
```

| Option | Accepted values |
| --- | --- |
| `--game` | `chess`, `checkers` |
| `--mode` | `single`, `two_player` |
| `--difficulty` | Integers from 1 to 5 |
| `--time-control` | `none`, `blitz`, `rapid`, `classical`, `esports`, `custom` |
| `--custom-time` | Minutes per player when the clock is set to `custom` |
| `--use-ml` | Request model evaluation with a trained model |

The game requires a graphical display. No web service or API key is needed.

### Training the ML Model

To train the machine learning model using past game data:

```bash
python ml_trainer.py --game chess --pgn games.pgn
```

Command-line options:
- `--game`: Choose between 'chess' or 'checkers' (default: chess)
- `--pgn`: Path to PGN file containing chess games for training (chess only)

## Game Controls

- Click on a piece to select it
- Click on a valid destination square to move the selected piece
- In single-player mode the AI responds after your move. In two-player mode, take turns on the same device.

## Project Structure

- `main.py`: Entry point for the application
- `game_engine.py`: Core game logic for chess and checkers
- `ai_engine.py`: Implementation of Minimax algorithm with Alpha-Beta pruning
- `ml_trainer.py`: Machine learning model training functionality
- `requirements.txt`: Required Python packages

## How It Works

### Game Engine

The game engine implements the rules for both Chess and Checkers games, handling the game state, valid moves, and board visualization.

### AI Engine

The AI uses the Minimax algorithm with Alpha-Beta pruning to search through possible future game states and choose the best move. The search depth is determined by the difficulty level.

### Machine Learning

The ML component uses scikit-learn to train a model that can evaluate board positions based on past game data. This can potentially improve the AI's decision-making beyond simple material counting.

## Testing

To verify the installation and functionality:

```bash
python test_game.py
```

To run an interactive demo:

```bash
python demo.py
```

## Troubleshooting

### Common Issues

1. **Module Import Errors**: Make sure to install dependencies using `python -m pip` instead of just `pip`
2. **Graphics Issues**: Ensure pygame is properly installed and your system supports graphics
3. **Menu Issues**: If the menu doesn't work, try using command-line arguments with `--skip-menu`

### Fixed Issues

- ✅ Dependency installation and import errors
- ✅ Menu system syntax errors
- ✅ Game engine initialization
- ✅ AI functionality and different difficulty levels
- ✅ Chess and checkers game logic
- ✅ Machine learning training capabilities

## Future Improvements

- Improve the UI with better graphics and animations
- Add more sophisticated ML features for board evaluation
- Implement opening book for chess
- Add game history and replay functionality
- Support for online play