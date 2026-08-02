# Sudoku Game - Flask Application

A modern, feature-rich Sudoku puzzle game built with Flask, featuring multiple difficulty levels, real-time validation, hints, timer, and a persistent leaderboard.

## Features

### Core Gameplay
- **Three Difficulty Levels**: Easy (40-45 clues), Medium (30-35 clues), Hard (22-28 clues)
- **Unique Puzzle Generation**: Every puzzle is validated to have exactly one unique solution
- **Live Input Validation**: Detects duplicates in rows, columns, and 3×3 boxes in real-time
- **Hint System**: Fill one correct cell with a click, locked to prevent editing

### Game Interface
- **Timer**: Displays elapsed time in MM:SS format, starts on puzzle load
- **Check Solution**: Validate complete board and highlight any incorrect entries
- **Message Feedback**: Real-time feedback on moves and puzzle status

### Scoring & Leaderboard
- **Top 10 Leaderboard**: Automatically saves and ranks completed puzzles by time
- **Persistent Storage**: Uses browser localStorage to maintain scores across sessions
- **Player Names**: Enter your name when completing a puzzle
- **Difficulty Tracking**: Each score records the difficulty level played

### User Experience
- **Dark Mode**: Toggle dark/light theme with persistent preference
- **Responsive Design**: Works seamlessly on desktop, tablet, and mobile devices
- **Keyboard Navigation**: Use arrow keys to navigate the board
- **Accessible Design**: 
  - ARIA labels for screen readers
  - High contrast focus indicators
  - Semantic HTML structure
  - Keyboard-only gameplay support
  - Respects prefers-reduced-motion

### Visual Design
- **3×3 Box Styling**: Alternating background colors for each Sudoku box
- **Focus States**: Clear visual indicators for interactive elements
- **Board Highlighting**: 
  - Prefilled cells (gray)
  - User entries (white/dark)
  - Valid entries (green)
  - Invalid/duplicate entries (red)
  - Hinted cells (yellow)

## Installation

### Prerequisites
- Python 3.10+
- pip (Python package manager)

### Setup

1. **Clone or download the project**
   ```bash
   cd github-copilot-python/starter
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Flask application**
   ```bash
   python run.py
   ```

4. **Open in browser**
   ```
   http://127.0.0.1:5000
   ```

## Running Tests

### Run all tests
```bash
python -m pytest tests/ -v
```

### Run with coverage report
```bash
python -m pytest tests/ --cov=app --cov-report=term-missing
```

### Run specific test file
```bash
python -m pytest tests/test_routes_extended.py -v
```

### Run tests matching pattern
```bash
python -m pytest tests/ -k "difficulty" -v
```

## Project Structure

```
starter/
├── app/
│   ├── __init__.py              # App factory (create_app)
│   ├── config.py                # Configuration classes
│   ├── models/
│   │   └── game.py              # GameSession model
│   ├── routes/
│   │   └── main.py              # Flask Blueprint with HTTP endpoints
│   ├── services/
│   │   └── sudoku_service.py    # Sudoku logic and utilities
│   ├── static/
│   │   ├── css/
│   │   │   └── styles.css       # Complete styling (dark mode, responsive)
│   │   └── js/
│   │       └── main.js          # Client-side game logic
│   └── templates/
│       └── index.html           # Main game page (Jinja2)
├── tests/
│   ├── test_app.py              # Basic route tests
│   ├── test_config.py           # Configuration tests
│   ├── test_difficulty_levels.py # Difficulty feature tests
│   ├── test_game_model.py        # GameSession model tests
│   ├── test_new_features.py      # Tests for unique validation, hints, etc.
│   ├── test_routes_extended.py   # Extended route tests
│   ├── test_sudoku_logic.py      # Sudoku logic tests
│   └── test_sudoku_service_extended.py # Service layer tests
├── run.py                       # Application entry point
├── pytest.ini                   # Pytest configuration
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## Technologies Used

### Backend
- **Flask** (>= 2.0): Lightweight Python web framework
- **Python** (3.10+): Server-side logic

### Frontend
- **HTML5**: Semantic markup with ARIA labels
- **CSS3**: 
  - CSS Custom Properties (variables)
  - CSS Grid and Flexbox
  - CSS Transitions and Animations
  - Dark mode support
  - Responsive media queries
- **Vanilla JavaScript**: No frameworks - pure ES6+
  - Async/await for API calls
  - localStorage for persistence
  - DOM manipulation and events

### Testing
- **pytest** (>= 8.0): Python testing framework
- **pytest-cov**: Code coverage analysis

## API Endpoints

### GET `/`
Returns the main game page.

**Response**: HTML page

### GET `/new?difficulty={easy|medium|hard}`
Generate and start a new puzzle.

**Parameters**:
- `difficulty` (optional): Puzzle difficulty level (default: "medium")

**Response**:
```json
{
  "puzzle": [[0, 1, 0, ...], ...],
  "difficulty": "medium"
}
```

### POST `/check`
Check if the submitted board is correct.

**Request**:
```json
{
  "board": [[1, 2, 3, ...], ...]
}
```

**Response**:
```json
{
  "incorrect": [[row, col], ...]
}
```

### POST `/hint`
Get a hint by filling one correct empty cell.

**Response**:
```json
{
  "row": 0,
  "col": 5,
  "value": 7
}
```

### POST `/validate`
Validate a single cell entry for duplicates.

**Request**:
```json
{
  "row": 0,
  "col": 0,
  "value": 5,
  "board": [[...], [...], ...]
}
```

**Response**:
```json
{
  "valid": true,
  "duplicates": [[row, col], ...]
}
```

## Game Instructions

1. **Start Game**: Select difficulty and click "New Game"
2. **Fill Cells**: Click or navigate with arrow keys to empty cells
3. **Type Numbers**: Enter 1-9 (invalid entries appear red with duplicates highlighted)
4. **Check Work**: Click "Check Solution" to validate (only works when all cells filled)
5. **Get Hints**: Click "Hint" to fill one correct cell (limited use)
6. **Complete**: When solved, enter your name to save to leaderboard
7. **View Scores**: Check Top 10 leaderboard on the right side
8. **Dark Mode**: Toggle with button in header

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| Arrow Keys | Navigate board |
| 1-9 | Enter number |
| Backspace | Clear cell |
| Delete | Clear cell |

## Code Quality

- **Test Coverage**: 100% (83 tests, 146 statements)
- **PEP 8 Compliant**: Follows Python style guidelines
- **Modular Architecture**: 
  - App Factory pattern for Flask initialization
  - Service layer for business logic
  - Model layer for state management
  - Blueprint routes for HTTP handlers

## Performance

- **Puzzle Generation**: ~1-2 seconds (with uniqueness validation)
- **Live Validation**: ~50ms per input
- **Hint Generation**: Instant
- **Check Solution**: Instant

## Browser Compatibility

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Mobile browsers (iOS Safari, Chrome Android)

## Local Storage

The application uses browser localStorage to persist:

**`sudoku_leaderboard`**: Top 10 scores
```json
[
  {"name": "Alice", "time": 245, "difficulty": "medium", "date": "2026-08-01T..."},
  ...
]
```

**`sudoku_dark_mode`**: Dark mode preference (`true` or `false`)

## Development

### Adding New Features

1. **Backend Logic**: Add to `app/services/sudoku_service.py`
2. **Routes**: Add endpoints to `app/routes/main.py`
3. **Frontend**: Update HTML (`app/templates/index.html`), CSS (`app/static/css/styles.css`), and JS (`app/static/js/main.js`)
4. **Tests**: Add test cases to `tests/` directory
5. **Run Tests**: Ensure `pytest` passes with 100% coverage

### Running in Development Mode

```bash
python run.py
```

The Flask development server runs at `http://localhost:5000` with auto-reload enabled.

## Troubleshooting

### Puzzles generate slowly
- Unique solution validation is computationally expensive; this is normal behavior

### Scores not saving
- Check browser localStorage is enabled
- Clear localStorage: Open DevTools → Application → Storage → Clear Site Data

### Dark mode not persisting
- Ensure cookies/storage are not blocked
- Check browser settings for site data permissions

## Future Enhancements

- [ ] Multiplayer gameplay
- [ ] Statistics tracking (games played, best times)
- [ ] Puzzle difficulty analysis
- [ ] Sound effects
- [ ] Puzzle import/export
- [ ] Database persistence (for deployed version)
- [ ] Achievement system
- [ ] Speed challenge mode

## License

MIT License - see LICENSE.txt

## Contributing

Pull requests are welcome. For major changes, please open an issue first.

## Support

For bugs or feature requests, please create an issue in the repository.
