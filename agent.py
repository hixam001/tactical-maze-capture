"""
agent.py — Hunter agent that uses Minimax with Alpha-Beta pruning to select moves.

Provides a high-level get_best_move() method that returns the best move
along with performance metrics.
"""

import time
import math
from minimax import minimax_alpha_beta
from search import get_algorithm

MINIMAX_DEPTH = 2  # Hunter move → Prey response → Hunter move


class Agent:
    """Autonomous Hunter agent powered by Minimax + Alpha-Beta pruning."""

    def __init__(self, algorithm_name='A*'):
        """
        Initialize the agent with a pathfinding algorithm.

        Args:
            algorithm_name: one of 'A*', 'BFS', 'DFS', 'UCS'
        """
        self.algorithm_name = algorithm_name

    def get_best_move(self, board):
        """
        Compute the best move for the Hunter.

        Args:
            board: current Board state

        Returns:
            (best_move, metrics_dict) where:
                best_move: (row, col) tuple or None
                metrics_dict: {
                    'distance': int or float,
                    'nodes_expanded': int,
                    'time_ms': float
                }
        """
        t0 = time.perf_counter()

        # Run minimax
        score, best_move = minimax_alpha_beta(
            board, MINIMAX_DEPTH, -math.inf, math.inf, True, self.algorithm_name
        )

        elapsed = (time.perf_counter() - t0) * 1000

        # Compute distance metric for display
        algo = get_algorithm(self.algorithm_name)
        distance, nodes_expanded, search_time = algo(
            board, board.hunter_pos, board.prey_pos
        )

        metrics = {
            'distance': distance,
            'nodes_expanded': nodes_expanded,
            'time_ms': round(elapsed, 2),
            'search_time_ms': round(search_time, 2),
        }

        return best_move, metrics
