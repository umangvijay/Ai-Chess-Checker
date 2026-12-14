"""Regression tests for search on a small, deterministic game tree."""
import unittest
from ai_engine import MinimaxAI


class Tree:
    game_over = False

    def __init__(self):
        self.board = []

    def get_valid_moves(self):
        return [0, 1]

    def make_move(self, move):
        self.board.append(move)


class SearchTests(unittest.TestCase):
    def search(self, scores):
        ai = MinimaxAI.__new__(MinimaxAI)
        ai.game = Tree()
        visited = []

        def evaluate():
            a, b = ai.game.board
            visited.append((a, b))
            return scores[a][b]

        ai.evaluate_position = evaluate
        value = ai.minimax(2, True, float("-inf"), float("inf"))
        self.assertEqual(ai.game.board, [])
        return value, visited

    def test_maximizes_worst_reply(self):
        value, _ = self.search([[5, -2], [2, 3]])
        self.assertEqual(value, 2)

    def test_prunes_dominated_reply(self):
        value, visited = self.search([[5, 4], [1, 9]])
        self.assertEqual(value, 4)
        self.assertNotIn((1, 1), visited)
