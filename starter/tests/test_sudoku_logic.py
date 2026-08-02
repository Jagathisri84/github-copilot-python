"""
Tests for Sudoku logic and game mechanics.

Verifies puzzle generation, validation, and board operations.
"""

from app.services import sudoku_service


def is_valid_solution(board):
    """Helper to validate a complete Sudoku solution."""
    size = sudoku_service.SIZE
    expected = set(range(1, size + 1))

    for row in board:
        if set(row) != expected:
            return False

    for col in range(size):
        if {board[row][col] for row in range(size)} != expected:
            return False

    for box_row in range(0, size, 3):
        for box_col in range(0, size, 3):
            values = {
                board[row][col]
                for row in range(box_row, box_row + 3)
                for col in range(box_col, box_col + 3)
            }
            if values != expected:
                return False

    return True


def test_create_empty_board_returns_9x9_zero_grid():
    """Test that create_empty_board returns a 9x9 grid of zeros."""
    board = sudoku_service.create_empty_board()

    assert len(board) == sudoku_service.SIZE
    assert all(len(row) == sudoku_service.SIZE for row in board)
    assert all(cell == sudoku_service.EMPTY for row in board for cell in row)


def test_is_safe_detects_conflicts_in_row_column_and_box():
    """Test that is_safe correctly detects Sudoku rule violations."""
    # Test row conflict
    board = sudoku_service.create_empty_board()
    board[0][0] = 5
    board[0][1] = 5
    assert sudoku_service.is_safe(board, 0, 2, 5) is False

    # Test column conflict
    board = sudoku_service.create_empty_board()
    board[0][0] = 7
    board[1][0] = 7
    assert sudoku_service.is_safe(board, 2, 0, 7) is False

    # Test 3x3 box conflict
    board = sudoku_service.create_empty_board()
    board[0][0] = 3
    board[1][1] = 3
    assert sudoku_service.is_safe(board, 2, 2, 3) is False


def test_is_safe_allows_valid_placement():
    """Test that is_safe allows valid placements."""
    board = sudoku_service.create_empty_board()

    assert sudoku_service.is_safe(board, 0, 0, 1) is True


def test_fill_board_creates_complete_valid_solution():
    """Test that fill_board creates a completely filled valid board."""
    board = sudoku_service.create_empty_board()

    solved = sudoku_service.fill_board(board)

    assert solved is True
    assert is_valid_solution(board) is True


def test_generate_puzzle_returns_puzzle_and_solution():
    """Test that generate_puzzle returns both puzzle and solution."""
    puzzle, solution = sudoku_service.generate_puzzle(clues=35)

    assert len(puzzle) == sudoku_service.SIZE
    assert len(solution) == sudoku_service.SIZE
    assert puzzle != solution
    assert is_valid_solution(solution) is True


def test_generate_puzzle_contains_some_empty_cells():
    """Test that generated puzzles have empty cells."""
    puzzle, _ = sudoku_service.generate_puzzle(clues=35)

    assert any(cell == sudoku_service.EMPTY for row in puzzle for cell in row)


def test_find_incorrect_cells_returns_mismatches():
    """Test that find_incorrect_cells finds all differences."""
    board = sudoku_service.create_empty_board()
    solution = sudoku_service.create_empty_board()

    board[0][0] = 5
    solution[0][0] = 3
    board[1][1] = 7
    solution[1][1] = 9

    incorrect = sudoku_service.find_incorrect_cells(board, solution)

    assert len(incorrect) == 2
    assert [0, 0] in incorrect
    assert [1, 1] in incorrect


def test_find_incorrect_cells_empty_when_matching():
    """Test that find_incorrect_cells returns empty when boards match."""
    board = sudoku_service.create_empty_board()
    solution = sudoku_service.create_empty_board()

    board[0][0] = 5
    solution[0][0] = 5

    incorrect = sudoku_service.find_incorrect_cells(board, solution)

    assert len(incorrect) == 0
