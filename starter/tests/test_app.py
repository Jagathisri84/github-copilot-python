"""
Tests for Flask application routes.

Verifies that endpoints return expected responses and handle errors correctly.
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


def test_index_page_returns_200(client):
    """Test that the home page loads successfully."""
    response = client.get("/")

    assert response.status_code == 200
    assert b"Sudoku Game" in response.data


def test_new_game_returns_puzzle_payload(client):
    """Test that the /new endpoint returns a valid puzzle."""
    response = client.get("/new?clues=35")

    assert response.status_code == 200
    payload = response.get_json()
    assert "puzzle" in payload
    assert len(payload["puzzle"]) == 9
    assert all(len(row) == 9 for row in payload["puzzle"])


def test_check_solution_requires_active_game(client):
    """Test that /check returns error when no game is active."""
    response = client.post(
        "/check",
        json={"board": [[0 for _ in range(9)] for _ in range(9)]},
    )

    assert response.status_code == 400
    assert response.get_json()["error"] == "No game in progress"


def test_check_solution_with_active_game(client):
    """Test that /check returns incorrect cells for a puzzle."""
    # Start a new game
    client.get("/new?clues=35")

    # Send a blank board (all zeros)
    response = client.post(
        "/check",
        json={"board": [[0 for _ in range(9)] for _ in range(9)]},
    )

    assert response.status_code == 200
    payload = response.get_json()
    assert "incorrect" in payload
    # Since the board is all zeros and the solution is not, there should be incorrect cells
    assert len(payload["incorrect"]) > 0
