"""
Main Flask routes for the Sudoku application.

Handles puzzle generation, validation, and game interactions.
"""

from flask import Blueprint, render_template, jsonify, request

from app.models.game import GameSession
from app.services import sudoku_service

main_bp = Blueprint("main", __name__)

# Keep a global game session for the current player
GAME_SESSION = GameSession()


@main_bp.route("/")
def index():
    """Render the main game page."""
    return render_template("index.html")


@main_bp.route("/new")
def new_game():
    """
    Generate and start a new Sudoku game.

    Query Parameters:
        difficulty (str): Puzzle difficulty - "easy", "medium", or "hard" (default: "medium").

    Returns:
        JSON object with puzzle and difficulty level.

    Raises:
        400 if difficulty is invalid.
    """
    difficulty = request.args.get("difficulty", "medium").lower()

    try:
        clues = sudoku_service.get_clues_for_difficulty(difficulty)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    puzzle, solution = sudoku_service.generate_puzzle(clues)
    GAME_SESSION.start_game(puzzle, solution, difficulty)

    return jsonify({
        "puzzle": puzzle,
        "difficulty": difficulty,
    })


@main_bp.route("/check", methods=["POST"])
def check_solution():
    """
    Check the current board against the solution.

    Expected JSON body:
        {
            "board": [[...], [...], ...]  # 9x9 board with user entries
        }

    Returns:
        JSON object with list of incorrect cell coordinates,
        or error message if no game is active or invalid board.
    """
    if not GAME_SESSION.has_active_game():
        return jsonify({"error": "No game in progress"}), 400

    data = request.json
    if not data or "board" not in data:
        return jsonify({"error": "Invalid request: missing board"}), 400

    board = data.get("board")
    if not board:
        return jsonify({"error": "Invalid request: board is empty"}), 400

    solution = GAME_SESSION.solution

    incorrect = sudoku_service.find_incorrect_cells(board, solution)

    return jsonify({"incorrect": incorrect})


@main_bp.route("/hint", methods=["POST"])
def hint():
    """
    Provide a hint by filling one correct empty or incorrect cell.

    Accepts optional JSON body with 'board' to reflect current client board state.

    Returns:
        JSON object with row, col, value, or error if no game active or no hint needed.
    """
    if not GAME_SESSION.has_active_game():
        return jsonify({"error": "No game in progress"}), 400

    data = request.get_json(silent=True) or {}
    current_board = data.get("board") if isinstance(data, dict) else None

    hint_data = sudoku_service.get_hint(
        GAME_SESSION.puzzle,
        GAME_SESSION.solution,
        current_board=current_board,
    )

    if hint_data is None:
        return jsonify({"error": "No more empty cells"}), 400

    return jsonify(hint_data)


@main_bp.route("/validate", methods=["POST"])
def validate_entry():
    """
    Validate a single cell entry for live validation.

    Expected JSON body:
        {
            "row": int,
            "col": int,
            "value": int,
            "board": [[...], [...], ...]
        }

    Returns:
        JSON object with 'valid' (bool) and 'duplicates' (list of positions).
    """
    if not GAME_SESSION.has_active_game():
        return jsonify({"error": "No game in progress"}), 400

    data = request.json
    if not data or "row" not in data or "col" not in data or "value" not in data:
        return jsonify({"error": "Invalid request"}), 400

    row = data.get("row")
    col = data.get("col")
    value = data.get("value")
    board = data.get("board", [])

    if value == 0:
        return jsonify({"valid": True, "duplicates": []})

    # Check for duplicates in row, column, and 3x3 box
    duplicates = []

    # Check row
    for j in range(9):
        if j != col and board[row][j] == value:
            duplicates.append([row, j])

    # Check column
    for i in range(9):
        if i != row and board[i][col] == value:
            duplicates.append([i, col])

    # Check 3x3 box
    box_row = row - row % 3
    box_col = col - col % 3
    for i in range(3):
        for j in range(3):
            r, c = box_row + i, box_col + j
            if (r, c) != (row, col) and board[r][c] == value:
                duplicates.append([r, c])

    valid = len(duplicates) == 0
    return jsonify({"valid": valid, "duplicates": duplicates})
