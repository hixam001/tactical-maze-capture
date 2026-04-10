"""
board.py — Grid state management, obstacle handling, and move validation.

Represents the 10×10 game board with Hunter and Prey positions,
obstacle placement, and all movement logic.
"""

import copy

GRID_SIZE = 10
CELL_SIZE = 50


class Board:
    """Manages the game grid, positions, obstacles, and move validation."""

    def __init__(self):
        self.grid_size = GRID_SIZE
        self.hunter_pos = (0, 0)
        self.prey_pos = (GRID_SIZE - 1, GRID_SIZE - 1)
        self.obstacles = set()

    def reset(self):
        """Reset board to initial state."""
        self.hunter_pos = (0, 0)
        self.prey_pos = (self.grid_size - 1, self.grid_size - 1)
        self.obstacles = set()

    def toggle_obstacle(self, row, col):
        """
        Add or remove an obstacle at (row, col).
        Cannot place on Hunter or Prey positions.
        Returns True if toggled successfully, False otherwise.
        """
        pos = (row, col)
        if pos == self.hunter_pos or pos == self.prey_pos:
            return False
        if not self.is_valid_cell(row, col):
            return False

        if pos in self.obstacles:
            self.obstacles.remove(pos)
        else:
            self.obstacles.add(pos)
        return True

    def is_valid_cell(self, row, col):
        """Check if (row, col) is within grid bounds."""
        return 0 <= row < self.grid_size and 0 <= col < self.grid_size

    def is_walkable(self, row, col):
        """Check if (row, col) is within bounds and not an obstacle."""
        return self.is_valid_cell(row, col) and (row, col) not in self.obstacles

    def get_neighbors(self, row, col):
        """Return list of valid adjacent cells (up, down, left, right)."""
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        neighbors = []
        for dr, dc in directions:
            nr, nc = row + dr, col + dc
            if self.is_walkable(nr, nc):
                neighbors.append((nr, nc))
        return neighbors

    def get_valid_moves(self, pos):
        """Return all walkable neighbor cells from a given position."""
        return self.get_neighbors(pos[0], pos[1])

    def move_prey(self, new_pos):
        """
        Move Prey to new_pos.
        Returns:
            'captured' — if Prey moved onto Hunter (Prey loses)
            'moved'    — if valid move completed
            'invalid'  — if move is not valid
        """
        row, col = new_pos
        old_row, old_col = self.prey_pos

        # Check adjacency (must be exactly 1 step in cardinal direction)
        dr = abs(row - old_row)
        dc = abs(col - old_col)
        if not ((dr == 1 and dc == 0) or (dr == 0 and dc == 1)):
            return 'invalid'

        # Check bounds
        if not self.is_valid_cell(row, col):
            return 'invalid'

        # Moving onto Hunter = Prey loses
        if new_pos == self.hunter_pos:
            self.prey_pos = new_pos
            return 'captured'

        # Check not an obstacle
        if new_pos in self.obstacles:
            return 'invalid'

        self.prey_pos = new_pos
        return 'moved'

    def move_hunter(self, new_pos):
        """
        Move Hunter to new_pos.
        Returns:
            'captured' — if Hunter moved onto Prey (Hunter wins)
            'moved'    — if valid move completed
            'invalid'  — if move is not valid
        """
        row, col = new_pos
        old_row, old_col = self.hunter_pos

        # Check adjacency
        dr = abs(row - old_row)
        dc = abs(col - old_col)
        if not ((dr == 1 and dc == 0) or (dr == 0 and dc == 1)):
            return 'invalid'

        if not self.is_valid_cell(row, col):
            return 'invalid'

        # Moving onto Prey = Hunter captures
        if new_pos == self.prey_pos:
            self.hunter_pos = new_pos
            return 'captured'

        if new_pos in self.obstacles:
            return 'invalid'

        self.hunter_pos = new_pos
        return 'moved'

    def is_game_over(self):
        """Check if Hunter and Prey occupy the same cell."""
        return self.hunter_pos == self.prey_pos

    def clone(self):
        """Create a deep copy of the board for minimax exploration."""
        new_board = Board()
        new_board.grid_size = self.grid_size
        new_board.hunter_pos = self.hunter_pos
        new_board.prey_pos = self.prey_pos
        new_board.obstacles = copy.copy(self.obstacles)
        return new_board

    def get_state_key(self):
        """Return a hashable representation of the current board state."""
        return (self.hunter_pos, self.prey_pos, frozenset(self.obstacles))
