"""
Sudoku game logic and utilities.

Provides puzzle generation, validation, and board operations.
"""

import copy
import random

SIZE = 9
EMPTY = 0

# Difficulty level configurations (min_clues, max_clues)
DIFFICULTY_LEVELS = {
    "easy": (40, 45),
    "medium": (30, 35),
    "hard": (22, 28),
}

DEFAULT_DIFFICULTY = "medium"


def deep_copy(board):
    """
    Create a deep copy of a Sudoku board.

    Args:
        board: 2D list representing the Sudoku board.

    Returns:
        A deep copy of the board.
    """
    return copy.deepcopy(board)


def create_empty_board():
    """
    Create a 9x9 empty Sudoku board.

    Returns:
        2D list with all cells set to EMPTY (0).
    """
    return [[EMPTY for _ in range(SIZE)] for _ in range(SIZE)]


def is_safe(board, row, col, num):
    """
    Check if placing a number at (row, col) is safe (doesn't violate Sudoku rules).

    Args:
        board: 2D list representing the Sudoku board.
        row: Row index (0-8).
        col: Column index (0-8).
        num: Number to place (1-9).

    Returns:
        True if placement is safe, False otherwise.
    """
    # Check row and column
    for x in range(SIZE):
        if board[row][x] == num or board[x][col] == num:
            return False

    # Check 3x3 box
    start_row = row - row % 3
    start_col = col - col % 3
    for i in range(3):
        for j in range(3):
            if board[start_row + i][start_col + j] == num:
                return False

    return True


def fill_board(board):
    """
    Recursively fill a Sudoku board with valid numbers using backtracking.

    Args:
        board: 2D list representing the Sudoku board.

    Returns:
        True if board was successfully filled, False otherwise.
    """
    for row in range(SIZE):
        for col in range(SIZE):
            if board[row][col] == EMPTY:
                possible = list(range(1, SIZE + 1))
                random.shuffle(possible)
                for candidate in possible:
                    if is_safe(board, row, col, candidate):
                        board[row][col] = candidate
                        if fill_board(board):
                            return True
                        board[row][col] = EMPTY
                return False
    return True


def remove_cells(board, clues):
    """
    Remove cells from a solved board to create a puzzle.

    Args:
        board: 2D list representing a solved Sudoku board.
        clues: Number of clues to keep in the puzzle.
    """
    attempts = SIZE * SIZE - clues
    while attempts > 0:
        row = random.randrange(SIZE)
        col = random.randrange(SIZE)
        if board[row][col] != EMPTY:
            board[row][col] = EMPTY
            attempts -= 1


def count_solutions(board, limit=2):
    """
    Count the number of solutions for a puzzle up to a limit.

    Args:
        board: 2D list representing a Sudoku puzzle.
        limit: Stop counting after reaching this number (default: 2).

    Returns:
        Number of solutions found (capped at limit).
    """
    solutions = [0]

    def backtrack(brd):
        if solutions[0] >= limit:
            return
        for row in range(SIZE):
            for col in range(SIZE):
                if brd[row][col] == EMPTY:
                    for num in range(1, SIZE + 1):
                        if is_safe(brd, row, col, num):
                            brd[row][col] = num
                            backtrack(brd)
                            brd[row][col] = EMPTY
                    return
        solutions[0] += 1

    backtrack(deep_copy(board))
    return solutions[0]


def generate_puzzle(clues=35):
    """
    Generate a random Sudoku puzzle with exactly one unique solution.

    Regenerates if the puzzle has multiple solutions. Falls back to returning
    puzzle anyway if max attempts is reached.

    Args:
        clues: Number of clues to include in the puzzle (default: 35).

    Returns:
        Tuple of (puzzle, solution) where both are 2D lists.
    """
    max_attempts = 3
    for _ in range(max_attempts):
        board = create_empty_board()
        fill_board(board)
        solution = deep_copy(board)
        remove_cells(board, clues)
        puzzle = deep_copy(board)

        # Verify the puzzle has exactly one solution
        if count_solutions(puzzle) == 1:
            return puzzle, solution

    # If we can't generate a unique puzzle after max_attempts, return anyway
    return puzzle, solution


def is_valid_solution(board):
    """
    Check if a board is a valid completed Sudoku solution.

    Args:
        board: 2D list representing the Sudoku board.

    Returns:
        True if board is a valid solution, False otherwise.
    """
    expected = set(range(1, SIZE + 1))

    # Check rows
    for row in board:
        if set(row) != expected:
            return False

    # Check columns
    for col in range(SIZE):
        if {board[row][col] for row in range(SIZE)} != expected:
            return False

    # Check 3x3 boxes
    for box_row in range(0, SIZE, 3):
        for box_col in range(0, SIZE, 3):
            values = {
                board[row][col]
                for row in range(box_row, box_row + 3)
                for col in range(box_col, box_col + 3)
            }
            if values != expected:
                return False

    return True


def validate_move(board, solution, row, col, value):
    """
    Validate a single move against the solution.

    Args:
        board: 2D list representing the current board state.
        solution: 2D list representing the solution.
        row: Row index.
        col: Column index.
        value: Value to check.

    Returns:
        True if the move is correct, False otherwise.
    """
    return value == solution[row][col]


def find_incorrect_cells(board, solution):
    """
    Find all cells that don't match the solution.

    If the board is a complete and valid Sudoku solution according to Sudoku rules,
    returns an empty list.

    Args:
        board: 2D list representing the current board state.
        solution: 2D list representing the solution.

    Returns:
        List of [row, col] coordinates where board differs from solution.
    """
    if is_valid_solution(board):
        return []

    incorrect = []
    for i in range(SIZE):
        for j in range(SIZE):
            if board[i][j] != solution[i][j]:
                incorrect.append([i, j])
    return incorrect


def get_clues_for_difficulty(difficulty):
    """
    Get the number of clues for a given difficulty level.

    Args:
        difficulty: One of "easy", "medium", or "hard" (case-insensitive).

    Returns:
        Random number of clues within the difficulty range.

    Raises:
        ValueError: If difficulty is not recognized.
    """
    difficulty = difficulty.lower()

    if difficulty not in DIFFICULTY_LEVELS:
        raise ValueError(
            f"Invalid difficulty '{difficulty}'. "
            f"Must be one of: {', '.join(DIFFICULTY_LEVELS.keys())}"
        )

    min_clues, max_clues = DIFFICULTY_LEVELS[difficulty]
    return random.randint(min_clues, max_clues)


def get_empty_cells(board):
    """
    Get all empty cells in a puzzle.

    Args:
        board: 2D list representing a Sudoku puzzle.

    Returns:
        List of [row, col] coordinates for empty cells.
    """
    empty = []
    for i in range(SIZE):
        for j in range(SIZE):
            if board[i][j] == EMPTY:
                empty.append([i, j])
    return empty


def get_hint(puzzle, solution, current_board=None):
    """
    Provide a hint by filling one empty or incorrect cell with the correct answer.

    Args:
        puzzle: 2D list representing the current puzzle state.
        solution: 2D list representing the solution.
        current_board: Optional 2D list representing current client board state.

    Returns:
        A dict with keys 'row', 'col', and 'value', or None if no empty/incorrect cells.
    """
    board_to_check = current_board if current_board else puzzle

    empty_cells = get_empty_cells(board_to_check)
    if empty_cells:
        row, col = random.choice(empty_cells)
    else:
        incorrect_cells = find_incorrect_cells(board_to_check, solution)
        if incorrect_cells:
            row, col = random.choice(incorrect_cells)
        else:
            return None

    value = solution[row][col]
    puzzle[row][col] = value
    if current_board:
        current_board[row][col] = value

    return {
        "row": row,
        "col": col,
        "value": value,
    }
