"""
Game state model.

Represents the current active game session with puzzle and solution.
"""


class GameSession:
    """
    Represents an active Sudoku game session.

    Stores the puzzle, solution, and difficulty level for the current game.
    """

    def __init__(self, puzzle=None, solution=None, difficulty=None):
        """
        Initialize a game session.

        Args:
            puzzle: 2D list representing the puzzle (clues).
            solution: 2D list representing the solution.
            difficulty: Difficulty level ("easy", "medium", or "hard").
        """
        self.puzzle = puzzle
        self.solution = solution
        self.difficulty = difficulty

    def has_active_game(self):
        """
        Check if a game is currently active.

        Returns:
            True if both puzzle and solution are set, False otherwise.
        """
        return self.puzzle is not None and self.solution is not None

    def start_game(self, puzzle, solution, difficulty=None):
        """
        Start a new game session.

        Args:
            puzzle: 2D list representing the puzzle.
            solution: 2D list representing the solution.
            difficulty: Difficulty level of the puzzle.
        """
        self.puzzle = puzzle
        self.solution = solution
        self.difficulty = difficulty

    def reset(self):
        """Reset the game session."""
        self.puzzle = None
        self.solution = None
        self.difficulty = None
