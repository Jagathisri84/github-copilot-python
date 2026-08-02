"""
Tests for the GameSession model.

Verifies game session state management and lifecycle.
"""

from app.models.game import GameSession


def test_game_session_initialization_with_no_game():
    """Test that a new GameSession has no active game."""
    session = GameSession()

    assert session.has_active_game() is False
    assert session.puzzle is None
    assert session.solution is None


def test_game_session_initialization_with_puzzle_solution_and_difficulty():
    """Test GameSession initialization with puzzle, solution, and difficulty."""
    puzzle = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    solution = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    difficulty = "medium"

    session = GameSession(puzzle=puzzle, solution=solution, difficulty=difficulty)

    assert session.has_active_game() is True
    assert session.puzzle == puzzle
    assert session.solution == solution
    assert session.difficulty == difficulty


def test_game_session_start_game_with_difficulty():
    """Test starting a game session with difficulty level."""
    session = GameSession()
    puzzle = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    solution = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    difficulty = "hard"

    session.start_game(puzzle, solution, difficulty)

    assert session.has_active_game() is True
    assert session.puzzle == puzzle
    assert session.solution == solution
    assert session.difficulty == difficulty


def test_game_session_reset_clears_difficulty():
    """Test that reset clears difficulty."""
    session = GameSession()
    puzzle = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    solution = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]

    session.start_game(puzzle, solution, "easy")
    assert session.difficulty == "easy"

    session.reset()

    assert session.difficulty is None


def test_game_session_reset():
    """Test resetting a game session."""
    session = GameSession()
    puzzle = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    solution = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]

    session.start_game(puzzle, solution)
    assert session.has_active_game() is True

    session.reset()

    assert session.has_active_game() is False
    assert session.puzzle is None
    assert session.solution is None


def test_game_session_partial_initialization():
    """Test GameSession with only puzzle (no solution)."""
    puzzle = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    session = GameSession(puzzle=puzzle)

    assert session.has_active_game() is False


def test_game_session_partial_initialization_solution_only():
    """Test GameSession with only solution (no puzzle)."""
    solution = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    session = GameSession(solution=solution)

    assert session.has_active_game() is False
