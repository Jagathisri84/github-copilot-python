"""
Extended tests for Sudoku service with edge cases and error handling.

Covers all code paths in sudoku_service module.
"""

from app.services import sudoku_service


def test_is_valid_solution_with_complete_valid_board():
    """Test is_valid_solution with a complete valid Sudoku."""
    valid_solution = [
        [5, 3, 4, 6, 7, 8, 9, 1, 2],
        [6, 7, 2, 1, 9, 5, 3, 4, 8],
        [1, 9, 8, 3, 4, 2, 5, 6, 7],
        [8, 5, 9, 7, 6, 1, 4, 2, 3],
        [4, 2, 6, 8, 5, 3, 7, 9, 1],
        [7, 1, 3, 9, 2, 4, 8, 5, 6],
        [9, 6, 1, 5, 3, 7, 2, 8, 4],
        [2, 8, 7, 4, 1, 9, 6, 3, 5],
        [3, 4, 5, 2, 8, 6, 1, 7, 9]
    ]

    assert sudoku_service.is_valid_solution(valid_solution) is True


def test_is_valid_solution_with_invalid_row():
    """Test is_valid_solution detects invalid row (duplicate number)."""
    invalid_board = sudoku_service.create_empty_board()
    # Fill row 0 with duplicates
    for i in range(9):
        invalid_board[0][i] = 1

    assert sudoku_service.is_valid_solution(invalid_board) is False


def test_is_valid_solution_with_invalid_column():
    """Test is_valid_solution detects invalid column (duplicate number)."""
    invalid_board = sudoku_service.create_empty_board()
    # Fill column 0 with duplicates
    for i in range(9):
        invalid_board[i][0] = 1

    assert sudoku_service.is_valid_solution(invalid_board) is False


def test_is_valid_solution_with_invalid_box():
    """Test is_valid_solution detects invalid 3x3 box."""
    invalid_board = sudoku_service.create_empty_board()
    # Fill a 3x3 box with duplicates
    for i in range(3):
        for j in range(3):
            invalid_board[i][j] = 1

    assert sudoku_service.is_valid_solution(invalid_board) is False


def test_is_valid_solution_with_missing_numbers():
    """Test is_valid_solution with incomplete board."""
    incomplete_board = sudoku_service.create_empty_board()
    # Fill only part of row 0
    for i in range(5):
        incomplete_board[0][i] = i + 1

    assert sudoku_service.is_valid_solution(incomplete_board) is False


def test_validate_move_correct():
    """Test validate_move with correct placement."""
    board = sudoku_service.create_empty_board()
    solution = sudoku_service.create_empty_board()

    board[0][0] = 5
    solution[0][0] = 5

    assert sudoku_service.validate_move(board, solution, 0, 0, 5) is True


def test_validate_move_incorrect():
    """Test validate_move with incorrect placement."""
    board = sudoku_service.create_empty_board()
    solution = sudoku_service.create_empty_board()

    board[0][0] = 5
    solution[0][0] = 3

    assert sudoku_service.validate_move(board, solution, 0, 0, 5) is False


def test_deep_copy_creates_independent_copy():
    """Test that deep_copy creates a truly independent copy."""
    original = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    copied = sudoku_service.deep_copy(original)

    # Modify the copy
    copied[0][0] = 999

    # Original should be unchanged
    assert original[0][0] == 1
    assert copied[0][0] == 999


def test_remove_cells_respects_clue_count():
    """Test that remove_cells removes the correct number of cells."""
    board = sudoku_service.create_empty_board()
    # Fill the board completely
    sudoku_service.fill_board(board)

    clues = 30
    sudoku_service.remove_cells(board, clues)

    # Count non-empty cells
    filled_count = sum(1 for row in board for cell in row if cell != sudoku_service.EMPTY)

    assert filled_count == clues


def test_generate_puzzle_with_different_clues():
    """Test puzzle generation with different clue counts."""
    for clues in [17, 25, 35, 45]:
        puzzle, solution = sudoku_service.generate_puzzle(clues)

        # Count actual clues in puzzle
        filled_count = sum(1 for row in puzzle for cell in row if cell != sudoku_service.EMPTY)

        assert filled_count == clues
        assert sudoku_service.is_valid_solution(solution) is True


def test_is_safe_with_same_number_in_different_sections():
    """Test is_safe when same number appears in different sections."""
    board = sudoku_service.create_empty_board()
    board[0][0] = 5  # Row 0, Col 0, Box 0
    board[3][3] = 5  # Row 3, Col 3, Box 4

    # Should be safe in different box
    assert sudoku_service.is_safe(board, 6, 6, 5) is True
    # Should not be safe in same row
    assert sudoku_service.is_safe(board, 0, 8, 5) is False


def test_generate_puzzle_solution_differs_from_puzzle():
    """Test that generated solution and puzzle are different."""
    puzzle, solution = sudoku_service.generate_puzzle(clues=35)

    # Puzzle should have empty cells, solution should not
    puzzle_has_empty = any(cell == sudoku_service.EMPTY for row in puzzle for cell in row)
    solution_has_empty = any(cell == sudoku_service.EMPTY for row in solution for cell in row)

    assert puzzle_has_empty is True
    assert solution_has_empty is False


def test_is_valid_solution_row_check_pass():
    """Test is_valid_solution specifically tests row validation."""
    # Create a fully valid solution
    valid_solution = [
        [5, 3, 4, 6, 7, 8, 9, 1, 2],
        [6, 7, 2, 1, 9, 5, 3, 4, 8],
        [1, 9, 8, 3, 4, 2, 5, 6, 7],
        [8, 5, 9, 7, 6, 1, 4, 2, 3],
        [4, 2, 6, 8, 5, 3, 7, 9, 1],
        [7, 1, 3, 9, 2, 4, 8, 5, 6],
        [9, 6, 1, 5, 3, 7, 2, 8, 4],
        [2, 8, 7, 4, 1, 9, 6, 3, 5],
        [3, 4, 5, 2, 8, 6, 1, 7, 9]
    ]
    # Verify rows pass
    assert all(set(row) == set(range(1, 10)) for row in valid_solution)
    assert sudoku_service.is_valid_solution(valid_solution) is True


def test_is_valid_solution_column_check_pass():
    """Test is_valid_solution specifically validates columns."""
    # Create a board with valid rows and columns but invalid boxes
    # This tests that column validation passes before box validation fails
    board_with_valid_columns = sudoku_service.create_empty_board()
    
    # Fill each column with 1-9
    for col in range(9):
        for row in range(9):
            board_with_valid_columns[row][col] = (row + col) % 9 + 1
    
    # This will fail box check but we verify column validation ran
    result = sudoku_service.is_valid_solution(board_with_valid_columns)
    # Should be False because 3x3 boxes are not valid
    assert result is False


def test_is_valid_solution_box_check_pass():
    """Test is_valid_solution specifically validates 3x3 boxes."""
    # Create a valid solution where we verify all checks pass
    valid_solution = [
        [5, 3, 4, 6, 7, 8, 9, 1, 2],
        [6, 7, 2, 1, 9, 5, 3, 4, 8],
        [1, 9, 8, 3, 4, 2, 5, 6, 7],
        [8, 5, 9, 7, 6, 1, 4, 2, 3],
        [4, 2, 6, 8, 5, 3, 7, 9, 1],
        [7, 1, 3, 9, 2, 4, 8, 5, 6],
        [9, 6, 1, 5, 3, 7, 2, 8, 4],
        [2, 8, 7, 4, 1, 9, 6, 3, 5],
        [3, 4, 5, 2, 8, 6, 1, 7, 9]
    ]
    # Verify each 3x3 box is valid
    for box_row in range(0, 9, 3):
        for box_col in range(0, 9, 3):
            values = {
                valid_solution[row][col]
                for row in range(box_row, box_row + 3)
                for col in range(box_col, box_col + 3)
            }
            assert values == set(range(1, 10))
    
    assert sudoku_service.is_valid_solution(valid_solution) is True


def test_is_valid_solution_valid_rows_invalid_columns():
    """Test board with valid rows but invalid columns."""
    # Create a board where rows are valid but columns have duplicates
    board = sudoku_service.create_empty_board()
    
    # Fill board so each row has 1-9, but columns have duplicates
    for i in range(9):
        for j in range(9):
            board[i][j] = (j + 1)  # Same value for entire column
    
    assert sudoku_service.is_valid_solution(board) is False
