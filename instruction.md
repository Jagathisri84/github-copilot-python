# Workspace Copilot Instructions

The runnable Sudoku application is in [`starter`](starter). Its detailed,
app-local instructions are in [`starter/instruction.md`](starter/instruction.md).

- Keep Flask game logic in `starter/app/services`, request handling in
  `starter/app/routes`, and browser behavior in the static JavaScript and CSS.
- Preserve the 9 by 9 integer-board contract (`0` is empty) and keep solutions
  on the server.
- Use plain CSS and vanilla JavaScript for the existing UI. Maintain keyboard
  support, ARIA labels, responsive sizing, and the alternating 3 by 3 box-tone
  pattern in both color modes.
- A solution check must highlight every blank or wrong editable cell. A hint
  fills and locks exactly one valid cell.
- Store only user preferences and the Top 10 leaderboard in `localStorage`;
  parse stored values safely and refresh the table after saving a completed game.
- Add focused tests for backend behavior and run `python -m pytest tests -q`
  from `starter` for application changes.
