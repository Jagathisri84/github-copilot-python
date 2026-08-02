"""
Extended tests for Flask routes with edge cases and error scenarios.

Covers all code paths and error handling in the main routes.
"""

import pytest

from app import create_app
from app.config import TestingConfig
from app.routes.main import GAME_SESSION


@pytest.fixture
def app():
    """Create and configure a test Flask app."""
    app = create_app(config=TestingConfig)
    return app


@pytest.fixture
def client(app):
    """Create a test client for the Flask app."""
    with app.test_client() as client:
        # Reset game session before each test
        GAME_SESSION.reset()
        yield client


def test_new_game_with_easy_difficulty(client):
    """Test /new endpoint with easy difficulty."""
    response = client.get("/new?difficulty=easy")

    assert response.status_code == 200
    payload = response.get_json()
    assert "puzzle" in payload
    assert payload["difficulty"] == "easy"

    # Count filled cells in puzzle (easy: 40-45)
    filled_count = sum(1 for row in payload["puzzle"] for cell in row if cell != 0)
    assert 40 <= filled_count <= 45


def test_new_game_with_medium_difficulty(client):
    """Test /new endpoint with medium difficulty."""
    response = client.get("/new?difficulty=medium")

    assert response.status_code == 200
    payload = response.get_json()
    assert "puzzle" in payload
    assert payload["difficulty"] == "medium"

    # Count filled cells in puzzle (medium: 30-35)
    filled_count = sum(1 for row in payload["puzzle"] for cell in row if cell != 0)
    assert 30 <= filled_count <= 35


def test_new_game_with_hard_difficulty(client):
    """Test /new endpoint with hard difficulty."""
    response = client.get("/new?difficulty=hard")

    assert response.status_code == 200
    payload = response.get_json()
    assert "puzzle" in payload
    assert payload["difficulty"] == "hard"

    # Count filled cells in puzzle (hard: 22-28)
    filled_count = sum(1 for row in payload["puzzle"] for cell in row if cell != 0)
    assert 22 <= filled_count <= 28


def test_new_game_with_invalid_difficulty(client):
    """Test /new endpoint with invalid difficulty level."""
    response = client.get("/new?difficulty=impossible")

    assert response.status_code == 400
    assert "error" in response.get_json()
    assert "Invalid difficulty" in response.get_json()["error"]


def test_new_game_difficulty_case_insensitive(client):
    """Test that difficulty parameter is case insensitive."""
    response1 = client.get("/new?difficulty=EASY")
    response2 = client.get("/new?difficulty=easy")

    assert response1.status_code == 200
    assert response2.status_code == 200
    assert response1.get_json()["difficulty"] == "easy"
    assert response2.get_json()["difficulty"] == "easy"


def test_new_game_stores_difficulty_in_session(client):
    """Test that difficulty is stored in the game session."""
    client.get("/new?difficulty=hard")

    assert GAME_SESSION.difficulty == "hard"
    assert GAME_SESSION.has_active_game() is True


def test_new_game_with_default_difficulty(client):
    """Test /new endpoint uses default difficulty when not specified."""
    response = client.get("/new")

    assert response.status_code == 200
    payload = response.get_json()
    assert "puzzle" in payload
    assert "difficulty" in payload
    assert payload["difficulty"] == "medium"

    # Count filled cells (should be default medium: 30-35)
    filled_count = sum(1 for row in payload["puzzle"] for cell in row if cell != 0)
    assert 30 <= filled_count <= 35


def test_check_solution_with_empty_cells(client):
    """Test /check with partially filled board."""
    # Start a new game
    client.get("/new?difficulty=medium")

    # Create a board with some empty cells (zeros)
    board = [[0 for _ in range(9)] for _ in range(9)]

    response = client.post(
        "/check",
        json={"board": board},
    )

    assert response.status_code == 200
    payload = response.get_json()
    assert "incorrect" in payload


def test_check_solution_reports_all_missing_and_wrong_cells(client):
    """A check result identifies every blank and bad entry in one response."""
    response = client.get("/new?difficulty=easy")
    puzzle = response.get_json()["puzzle"]
    board = [row[:] for row in puzzle]
    expected_incorrect = [
        [row, col]
        for row in range(9)
        for col in range(9)
        if board[row][col] == 0
    ]

    wrong_row, wrong_col = expected_incorrect[0]
    solution_value = GAME_SESSION.solution[wrong_row][wrong_col]
    board[wrong_row][wrong_col] = 1 if solution_value != 1 else 2

    response = client.post("/check", json={"board": board})

    assert response.status_code == 200
    assert sorted(response.get_json()["incorrect"]) == sorted(expected_incorrect)


def test_check_solution_game_session_persistence(client):
    """Test that game session persists across multiple requests."""
    # Start a new game
    response1 = client.get("/new?clues=35")
    puzzle1 = response1.get_json()["puzzle"]

    # Check solution
    response2 = client.post(
        "/check",
        json={"board": [[0 for _ in range(9)] for _ in range(9)]},
    )

    assert response2.status_code == 200

    # Start a new game - should reset
    response3 = client.get("/new?clues=35")
    puzzle2 = response3.get_json()["puzzle"]

    # Puzzles may be the same or different (random generation)
    # But the game session should have been reset
    assert GAME_SESSION.has_active_game() is True


def test_index_page_content(client):
    """Test that index page has required elements."""
    response = client.get("/")

    assert response.status_code == 200
    data = response.data.decode()
    assert "Sudoku Game" in data
    assert "sudoku-board" in data
    assert "new-game" in data
    assert "check-solution" in data


def test_check_solution_correct_answer(client):
    """Test /check when all cells are correct."""
    # Start a new game
    response = client.get("/new?clues=17")  # Minimal puzzle
    puzzle = response.get_json()["puzzle"]

    # Get the solution from the game session
    solution = GAME_SESSION.solution

    # Send the solution
    response = client.post(
        "/check",
        json={"board": solution},
    )

    assert response.status_code == 200
    payload = response.get_json()
    assert len(payload["incorrect"]) == 0


def test_new_game_puzzle_structure(client):
    """Test that generated puzzle has valid structure."""
    response = client.get("/new?clues=35")

    assert response.status_code == 200
    payload = response.get_json()
    puzzle = payload["puzzle"]

    # Check structure
    assert len(puzzle) == 9
    assert all(len(row) == 9 for row in puzzle)
    assert all(isinstance(cell, int) for row in puzzle for cell in row)
    assert all(0 <= cell <= 9 for row in puzzle for cell in row)


def test_multiple_new_games(client):
    """Test that multiple new games can be started."""
    for _ in range(3):
        response = client.get("/new?clues=35")
        assert response.status_code == 200
        assert GAME_SESSION.has_active_game() is True


def test_check_solution_with_invalid_json(client):
    """Test /check with malformed JSON."""
    client.get("/new?clues=35")

    # Missing 'board' key
    response = client.post(
        "/check",
        json={"invalid_key": "value"},
    )

    assert response.status_code == 400
    assert "Invalid request" in response.get_json()["error"]


def test_check_solution_with_empty_board_field(client):
    """Test /check with empty board field."""
    client.get("/new?clues=35")

    response = client.post(
        "/check",
        json={"board": None},
    )

    assert response.status_code == 400
    assert "Invalid request" in response.get_json()["error"]


def test_check_solution_with_no_json(client):
    """Test /check with no JSON body."""
    client.get("/new?clues=35")

    response = client.post(
        "/check",
        data="",
    )

    # Flask returns 415 Unsupported Media Type for empty body without JSON content type
    assert response.status_code == 415


def test_static_files_path(app):
    """Test that static files are configured correctly."""
    # Check that the app has static configuration
    assert app.static_url_path == "/static"
    assert "static" in app.url_map._rules_by_endpoint


def test_app_factory_with_testing_config():
    """Test app factory creates app with correct config."""
    app = create_app(config=TestingConfig)

    assert app.config["TESTING"] is True
    assert app.config["DEBUG"] is False


def test_app_factory_default_config():
    """Test app factory uses DevelopmentConfig by default."""
    from app.config import DevelopmentConfig

    app = create_app()

    assert app.config["DEBUG"] is True
