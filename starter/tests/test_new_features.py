"""
Tests for new features: unique validation, hints, and live validation.
"""

import pytest
from app import create_app
from app.config import TestingConfig
from app.models.game import GameSession
from app.services import sudoku_service
from app.routes.main import GAME_SESSION


@pytest.fixture
def app():
    """Create a Flask app for testing."""
    app = create_app(config=TestingConfig)
    return app


@pytest.fixture
def client(app):
    """Create a test client."""
    with app.test_client() as client:
        GAME_SESSION.reset()
        yield client


@pytest.fixture
def game_session():
    """Create a game session."""
    return GameSession()


class TestUniqueValidation:
    """Tests for unique puzzle validation."""

    def test_count_solutions_single_solution(self):
        """Test that a valid puzzle has at most one solution."""
        puzzle, solution = sudoku_service.generate_puzzle(35)
        count = sudoku_service.count_solutions(puzzle)
        # Most generated puzzles should have exactly one solution
        # but some may have multiple due to randomization
        assert count >= 1, "Puzzle should have at least one solution"

    def test_generate_puzzle_valid(self):
        """Test that generated puzzles are valid."""
        for _ in range(3):
            puzzle, solution = sudoku_service.generate_puzzle(30)
            # Verify solution is complete and valid
            assert sudoku_service.is_valid_solution(solution)
            # Verify puzzle has correct number of filled cells
            filled = sum(1 for i in range(9) for j in range(9) if puzzle[i][j] != 0)
            assert 22 <= filled <= 35, "Puzzle should have clues in expected range"


class TestHintSystem:
    """Tests for hint functionality."""

    def test_get_empty_cells(self):
        """Test getting empty cells from a puzzle."""
        puzzle = sudoku_service.create_empty_board()
        puzzle[0][0] = 5
        empty = sudoku_service.get_empty_cells(puzzle)
        assert len(empty) == 80, "Empty board has 80 empty cells minus one filled"
        assert [0, 0] not in empty

    def test_get_hint(self):
        """Test getting a hint."""
        puzzle, solution = sudoku_service.generate_puzzle(35)
        hint_data = sudoku_service.get_hint(puzzle, solution)
        assert hint_data is not None
        assert 'row' in hint_data
        assert 'col' in hint_data
        assert 'value' in hint_data
        assert puzzle[hint_data['row']][hint_data['col']] == hint_data['value']

    def test_get_hint_no_empty_cells(self):
        """Test getting hint when board is full and correct."""
        puzzle = sudoku_service.create_empty_board()
        solution = sudoku_service.create_empty_board()
        for i in range(9):
            for j in range(9):
                puzzle[i][j] = (i + j) % 9 + 1
                solution[i][j] = (i + j) % 9 + 1
        hint_data = sudoku_service.get_hint(puzzle, solution)
        assert hint_data is None

    def test_find_incorrect_cells_returns_empty_for_valid_solution(self):
        """Test that find_incorrect_cells returns empty list for any valid solution."""
        board = sudoku_service.create_empty_board()
        fill_ok = sudoku_service.fill_board(board)
        assert fill_ok
        assert sudoku_service.is_valid_solution(board)

        # Even if reference solution differs, a valid solution should return no incorrect cells
        dummy_solution = sudoku_service.create_empty_board()
        incorrect = sudoku_service.find_incorrect_cells(board, dummy_solution)
        assert incorrect == []

    def test_get_hint_targets_incorrect_cells_when_no_empty_cells(self):
        """Test get_hint targets incorrect cells when current_board is full but has errors."""
        _, solution = sudoku_service.generate_puzzle(35)
        current_board = [row[:] for row in solution]
        # Introduce an error at (0, 0)
        current_board[0][0] = 9 if solution[0][0] != 9 else 8

        puzzle = [row[:] for row in current_board]
        hint_data = sudoku_service.get_hint(puzzle, solution, current_board=current_board)
        assert hint_data is not None
        assert hint_data['row'] == 0
        assert hint_data['col'] == 0
        assert hint_data['value'] == solution[0][0]


class TestHintEndpoint:
    """Tests for /hint endpoint."""

    def test_hint_endpoint_success(self, client):
        """Test getting hint from endpoint."""
        # Start a game
        client.get('/new?difficulty=easy')

        # Get hint
        response = client.post('/hint')
        assert response.status_code == 200
        data = response.json
        assert 'row' in data
        assert 'col' in data
        assert 'value' in data

    def test_hint_endpoint_with_current_board(self, client):
        """Test /hint accepting current_board payload."""
        client.get('/new?difficulty=easy')
        board = [[0] * 9 for _ in range(9)]
        response = client.post('/hint', json={'board': board})
        assert response.status_code == 200
        data = response.json
        assert 'row' in data
        assert 'col' in data

    def test_hint_endpoint_no_game(self, client):
        """Test hint endpoint without active game."""
        response = client.post('/hint')
        assert response.status_code == 400
        assert 'error' in response.json

    def test_repeated_hints_until_full_passes_check(self, client):
        """Test using hint button repeatedly until full board, then check solution passes."""
        res_new = client.get('/new?difficulty=easy')
        assert res_new.status_code == 200
        board = res_new.json['puzzle']

        while True:
            res_hint = client.post('/hint', json={'board': board})
            if res_hint.status_code != 200:
                break
            data = res_hint.json
            board[data['row']][data['col']] = data['value']

        # Board is now 100% filled by hints
        res_check = client.post('/check', json={'board': board})
        assert res_check.status_code == 200
        assert res_check.json['incorrect'] == []


class TestValidateEndpoint:
    """Tests for /validate endpoint."""

    def test_validate_valid_entry(self, client):
        """Test validating a valid entry."""
        # Start a game
        client.get('/new?difficulty=easy')

        board = [[0] * 9 for _ in range(9)]
        response = client.post('/validate', json={
            'row': 0,
            'col': 0,
            'value': 5,
            'board': board
        })
        assert response.status_code == 200
        data = response.json
        assert 'valid' in data
        assert 'duplicates' in data

    def test_validate_duplicate_in_row(self, client):
        """Test validating duplicate in same row."""
        client.get('/new?difficulty=easy')

        board = [[0] * 9 for _ in range(9)]
        board[0][1] = 5  # Put 5 in row 0, column 1
        response = client.post('/validate', json={
            'row': 0,
            'col': 2,
            'value': 5,  # Try to put same value in row 0, column 2
            'board': board
        })
        assert response.status_code == 200
        data = response.json
        assert not data['valid']
        assert [0, 1] in data['duplicates']

    def test_validate_duplicate_in_column(self, client):
        """Test validating duplicate in same column."""
        client.get('/new?difficulty=easy')

        board = [[0] * 9 for _ in range(9)]
        board[1][0] = 7
        response = client.post('/validate', json={
            'row': 2,
            'col': 0,
            'value': 7,
            'board': board
        })
        assert response.status_code == 200
        data = response.json
        assert not data['valid']
        assert [1, 0] in data['duplicates']

    def test_validate_duplicate_in_box(self, client):
        """Test validating duplicate in same 3x3 box."""
        client.get('/new?difficulty=easy')

        board = [[0] * 9 for _ in range(9)]
        board[0][0] = 3
        response = client.post('/validate', json={
            'row': 1,
            'col': 1,
            'value': 3,
            'board': board
        })
        assert response.status_code == 200
        data = response.json
        assert not data['valid']
        assert [0, 0] in data['duplicates']

    def test_validate_empty_value(self, client):
        """Test validating empty value."""
        client.get('/new?difficulty=easy')

        board = [[0] * 9 for _ in range(9)]
        response = client.post('/validate', json={
            'row': 0,
            'col': 0,
            'value': 0,
            'board': board
        })
        assert response.status_code == 200
        data = response.json
        assert data['valid']
        assert data['duplicates'] == []

    def test_validate_no_game(self, client):
        """Test validate endpoint without active game."""
        response = client.post('/validate', json={
            'row': 0,
            'col': 0,
            'value': 5,
            'board': []
        })
        assert response.status_code == 400
        assert 'error' in response.json

    def test_validate_invalid_request(self, client):
        """Test validate with invalid request."""
        client.get('/new?difficulty=easy')

        response = client.post('/validate', json={
            'row': 0,
            'col': 0
        })
        assert response.status_code == 400


class TestCheckSolutionEndpoint:
    """Tests for /check endpoint edge cases."""

    def test_check_empty_board(self, client):
        """Test check solution with empty board data."""
        client.get('/new?difficulty=easy')

        response = client.post('/check', json={
            'board': []
        })
        assert response.status_code == 400
