"""
Tests for Sudoku service difficulty level functions.

Covers difficulty-based puzzle generation and clue selection.
"""

from app.services import sudoku_service


def test_difficulty_levels_defined():
    """Test that all difficulty levels are defined."""
    assert "easy" in sudoku_service.DIFFICULTY_LEVELS
    assert "medium" in sudoku_service.DIFFICULTY_LEVELS
    assert "hard" in sudoku_service.DIFFICULTY_LEVELS


def test_difficulty_level_ranges():
    """Test that difficulty levels have correct ranges."""
    easy_range = sudoku_service.DIFFICULTY_LEVELS["easy"]
    medium_range = sudoku_service.DIFFICULTY_LEVELS["medium"]
    hard_range = sudoku_service.DIFFICULTY_LEVELS["hard"]

    assert easy_range == (40, 45)
    assert medium_range == (30, 35)
    assert hard_range == (22, 28)


def test_get_clues_for_easy():
    """Test get_clues_for_difficulty returns valid easy clues."""
    for _ in range(10):
        clues = sudoku_service.get_clues_for_difficulty("easy")
        assert 40 <= clues <= 45


def test_get_clues_for_medium():
    """Test get_clues_for_difficulty returns valid medium clues."""
    for _ in range(10):
        clues = sudoku_service.get_clues_for_difficulty("medium")
        assert 30 <= clues <= 35


def test_get_clues_for_hard():
    """Test get_clues_for_difficulty returns valid hard clues."""
    for _ in range(10):
        clues = sudoku_service.get_clues_for_difficulty("hard")
        assert 22 <= clues <= 28


def test_get_clues_invalid_difficulty():
    """Test get_clues_for_difficulty raises error for invalid difficulty."""
    try:
        sudoku_service.get_clues_for_difficulty("impossible")
        assert False, "Should have raised ValueError"
    except ValueError as e:
        assert "Invalid difficulty" in str(e)
        assert "impossible" in str(e)


def test_get_clues_case_insensitive():
    """Test that get_clues_for_difficulty is case insensitive."""
    clues1 = sudoku_service.get_clues_for_difficulty("easy")
    clues2 = sudoku_service.get_clues_for_difficulty("EASY")
    clues3 = sudoku_service.get_clues_for_difficulty("Easy")

    # All should be in valid range (actual values vary due to randomness)
    assert 40 <= clues1 <= 45
    assert 40 <= clues2 <= 45
    assert 40 <= clues3 <= 45


def test_generate_puzzle_easy_difficulty():
    """Test puzzle generation produces correct clue count for easy."""
    for _ in range(5):
        clues = sudoku_service.get_clues_for_difficulty("easy")
        puzzle, solution = sudoku_service.generate_puzzle(clues)

        filled_count = sum(1 for row in puzzle for cell in row if cell != sudoku_service.EMPTY)
        assert filled_count == clues


def test_generate_puzzle_medium_difficulty():
    """Test puzzle generation produces correct clue count for medium."""
    for _ in range(5):
        clues = sudoku_service.get_clues_for_difficulty("medium")
        puzzle, solution = sudoku_service.generate_puzzle(clues)

        filled_count = sum(1 for row in puzzle for cell in row if cell != sudoku_service.EMPTY)
        assert filled_count == clues


def test_generate_puzzle_hard_difficulty():
    """Test puzzle generation produces correct clue count for hard."""
    for _ in range(5):
        clues = sudoku_service.get_clues_for_difficulty("hard")
        puzzle, solution = sudoku_service.generate_puzzle(clues)

        filled_count = sum(1 for row in puzzle for cell in row if cell != sudoku_service.EMPTY)
        assert filled_count == clues


def test_default_difficulty_defined():
    """Test that default difficulty is set."""
    assert sudoku_service.DEFAULT_DIFFICULTY == "medium"
