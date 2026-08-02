# Copilot Instructions — Flask Sudoku

## Project map

This project is a small Flask Sudoku application. Keep server-side game rules in
`app/services/sudoku_service.py`, HTTP handling in `app/routes/main.py`, active
game state in `app/models/game.py`, and browser behavior in
`app/static/js/main.js`. The page template is `app/templates/index.html` and all
styles belong in `app/static/css/styles.css`.

Use the app factory in `app/__init__.py`; do not introduce global Flask apps or
new frameworks for a feature that vanilla JavaScript and CSS can handle.

## Backend rules

- Keep boards as 9 by 9 lists of integers, with `0` representing an empty cell.
- Validate request data at route boundaries and return clear JSON error messages.
- Keep puzzle generation, solution checking, and hint selection deterministic in
  their inputs and independently testable.
- Never send a puzzle's full solution to the browser. The client submits its
  board to `/check` and `/hint`; the server remains authoritative.
- A solution check must report every empty or incorrect editable cell, not stop
  at the first error.
- A hint fills one correct cell and the client must lock that cell afterward.

## Frontend rules

- Use accessible semantic HTML, plain CSS, and modern browser JavaScript.
- Preserve the 9 by 9 grid's keyboard navigation, clear focus indicators, and
  descriptive ARIA labels whenever changing the board.
- Assign every cell one of the `box-tone-a` or `box-tone-b` classes based on its
  3 by 3 box. The box pattern must alternate as `A B A / B A B / A B A` in both
  light and dark themes.
- Keep error feedback visually dominant: after **Check Solution**, all missing
  and wrong cells must remain visibly red even if a cell was selected earlier.
- Do not replace a cell's entire `className` when changing its state; preserve
  its box-tone class so alternating colors remain correct for clues and hints.
- Keep the board centered and use responsive cell sizing so it fits narrow
  mobile viewports without horizontal scrolling or layout jumps.

## Player data and state

- Store only leaderboard, theme, and other browser preferences in `localStorage`.
- Leaderboard entries contain player name, elapsed seconds, difficulty, hints,
  and timestamp. Sort by fastest time, retain only the top 10, and refresh the
  table immediately after a score is saved.
- Treat saved browser data as untrusted: handle invalid JSON safely and render
  names with `textContent`, not HTML interpolation.
- Capture the finished game's time, difficulty, and hint count before opening
  the name dialog, so saving cannot accidentally record a new game's state.

## Quality checks

- Add or update focused pytest coverage for service and route changes.
- Run `python -m pytest tests -q` from `starter` before handing off changes.
- Avoid unrelated refactors. Keep functions small, use docstrings for public
  Python helpers, and comment only non-obvious browser or Sudoku logic.
