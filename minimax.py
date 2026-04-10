"""
minimax.py — Minimax with Alpha-Beta pruning for the Hunter agent.

Evaluation function: -distance(Hunter, Prey) using a selected pathfinder.
Depth 2: Hunter move → Prey response → Hunter move.
"""

import math
from search import get_algorithm


def evaluate(board, algorithm_name):
    """
    Evaluate the board state from the Hunter's perspective.
    Returns -distance(Hunter, Prey). Higher is better for Hunter.
    If no path exists, returns a very negative value.
    """
    algo = get_algorithm(algorithm_name)
    distance, nodes, _ = algo(board, board.hunter_pos, board.prey_pos)

    if distance == float('inf'):
        return -1000  # No path — very bad for Hunter
    return -distance


def minimax_alpha_beta(board, depth, alpha, beta, is_maximizing, algorithm_name):
    """
    Minimax with Alpha-Beta pruning.

    Args:
        board: current Board state
        depth: remaining search depth
        alpha: best value the maximizer can guarantee
        beta: best value the minimizer can guarantee
        is_maximizing: True if Hunter's turn (maximizer)
        algorithm_name: which pathfinding algorithm to use for evaluation

    Returns:
        (best_score, best_move) where best_move is (row, col) or None
    """
    # Terminal: game over (capture)
    if board.is_game_over():
        if is_maximizing:
            # It's Hunter's turn but positions match — Hunter already won
            return 1000, None
        else:
            # It's Prey's turn but positions match — Prey walked into Hunter
            return 1000, None

    # Terminal: depth exhausted — evaluate
    if depth == 0:
        return evaluate(board, algorithm_name), None

    if is_maximizing:
        # Hunter's turn — maximize score
        moves = board.get_valid_moves(board.hunter_pos)
        if not moves:
            # Hunter has no legal moves — evaluate current state
            return evaluate(board, algorithm_name), None

        best_score = -math.inf
        best_move = moves[0]

        for move in moves:
            child = board.clone()
            result = child.move_hunter(move)

            if result == 'captured':
                # Immediate capture — best possible outcome
                return 1000, move

            score, _ = minimax_alpha_beta(
                child, depth - 1, alpha, beta, False, algorithm_name
            )

            if score > best_score:
                best_score = score
                best_move = move

            alpha = max(alpha, best_score)
            if beta <= alpha:
                break  # Beta cutoff

        return best_score, best_move

    else:
        # Prey's turn — minimize score (from Hunter's perspective)
        moves = board.get_valid_moves(board.prey_pos)
        if not moves:
            # Prey has no legal moves — Hunter wins
            return 1000, None

        best_score = math.inf
        best_move = moves[0]

        for move in moves:
            child = board.clone()
            child.prey_pos = move  # Simulate prey move directly

            # Check if prey moved onto hunter
            if child.prey_pos == child.hunter_pos:
                # Prey captured itself — good for Hunter
                score = 1000
            else:
                score, _ = minimax_alpha_beta(
                    child, depth - 1, alpha, beta, True, algorithm_name
                )

            if score < best_score:
                best_score = score
                best_move = move

            beta = min(beta, best_score)
            if beta <= alpha:
                break  # Alpha cutoff

        return best_score, best_move
