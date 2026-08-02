# Copilot Instructions — Flask Sudoku

This is the Copilot-recognized copy of the project instructions. The course
tooling copy is at [`instruction.md`](../instruction.md).

- The Flask app factory lives in `app/__init__.py`; use services for Sudoku
  logic, routes for JSON/HTTP validation, and `GameSession` for active game
  state.
- Boards are 9 by 9 integer lists and `0` means empty. Keep the full solution
  server-side and make `/check` return every missing or wrong cell.
- Use vanilla JavaScript and plain CSS. Preserve accessible keyboard behavior
  and ARIA labels when editing the UI.
- Each board input must keep its `box-tone-a` or `box-tone-b` class. The 3 by 3
  boxes alternate `A B A / B A B / A B A`, including prefilled and hinted cells,
  in light and dark mode.
- Check-result error styling overrides selection styling so every reported cell
  stays red. Hints fill and lock exactly one correct cell.
- Leaderboard data belongs in `localStorage`: safely parse it, render names with
  `textContent`, sort by time, retain ten entries, and refresh after saving.
- Verify changes with focused pytest tests, then run `python -m pytest tests -q`
  from the `starter` directory.
