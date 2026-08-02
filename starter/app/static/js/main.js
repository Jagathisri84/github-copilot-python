/**
 * Complete Sudoku game client with timer, validation, hints, and leaderboard.
 */

const SIZE = 9;
const LEADERBOARD_KEY = 'sudoku_leaderboard';
const DARK_MODE_KEY = 'sudoku_dark_mode';

let puzzle = [];
let currentDifficulty = 'medium';
let gameStartTime = null;
let timerInterval = null;
let hintedCells = new Set();
let completedGame = null;

/**
 * Return the checkerboard-style 3x3 box class for a cell.
 *
 * Keeping this information on every input makes the alternating box colors
 * independent from fragile CSS nth-child selectors.
 */
function getBoxToneClass(row, col) {
    const boxRow = Math.floor(row / 3);
    const boxCol = Math.floor(col / 3);
    return (boxRow + boxCol) % 2 === 0 ? 'box-tone-a' : 'box-tone-b';
}

/**
 * Initialize dark mode from localStorage.
 */
function initDarkMode() {
    const isDarkMode = localStorage.getItem(DARK_MODE_KEY) === 'true';
    if (isDarkMode) {
        document.body.classList.add('dark-mode');
        updateDarkModeButton();
    }
}

/**
 * Toggle dark mode and persist preference.
 */
function toggleDarkMode() {
    document.body.classList.toggle('dark-mode');
    const isDarkMode = document.body.classList.contains('dark-mode');
    localStorage.setItem(DARK_MODE_KEY, isDarkMode);
    updateDarkModeButton();
}

/**
 * Update dark mode button text.
 */
function updateDarkModeButton() {
    const btn = document.getElementById('dark-mode-toggle');
    if (document.body.classList.contains('dark-mode')) {
        btn.textContent = '☀️';
        btn.title = 'Switch to Light Mode';
    } else {
        btn.textContent = '🌙';
        btn.title = 'Switch to Dark Mode';
    }
}

/**
 * Format time in MM:SS format.
 */
function formatTime(seconds) {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
}

/**
 * Start the timer.
 */
function startTimer() {
    stopTimer();
    gameStartTime = Date.now();
    document.getElementById('timer').textContent = '00:00';
    timerInterval = setInterval(() => {
        const elapsed = Math.floor((Date.now() - gameStartTime) / 1000);
        document.getElementById('timer').textContent = formatTime(elapsed);
    }, 1000);
}

/**
 * Stop the timer.
 */
function stopTimer() {
    if (timerInterval) {
        clearInterval(timerInterval);
        timerInterval = null;
    }
}

/**
 * Get elapsed time in seconds.
 */
function getElapsedTime() {
    if (!gameStartTime) return 0;
    return Math.floor((Date.now() - gameStartTime) / 1000);
}

/**
 * Create the board DOM structure with 9x9 input cells.
 */
function createBoardElement() {
    const boardDiv = document.getElementById('sudoku-board');
    boardDiv.innerHTML = '';
    for (let i = 0; i < SIZE; i++) {
        const rowDiv = document.createElement('div');
        rowDiv.className = 'sudoku-row';
        for (let j = 0; j < SIZE; j++) {
            const input = document.createElement('input');
            input.type = 'text';
            input.maxLength = 1;
            input.inputMode = 'numeric';
            input.className = `sudoku-cell ${getBoxToneClass(i, j)}`;
            input.dataset.row = i;
            input.dataset.col = j;
            input.setAttribute('aria-label', `Row ${i + 1}, Column ${j + 1}`);

            input.addEventListener('input', (e) => {
                const val = e.target.value.replace(/[^1-9]/g, '');
                e.target.value = val;
                if (val) {
                    validateCell(e.target);
                } else {
                    clearCellValidation(e.target);
                }
                highlightRelatedCells(e.target);
            });

            input.addEventListener('keydown', (e) => {
                if (e.key === 'Backspace' || e.key === 'Delete') {
                    e.target.value = '';
                    clearCellValidation(e.target);
                    highlightRelatedCells(e.target);
                } else if (e.key === 'ArrowUp' || e.key === 'ArrowDown' || e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
                    navigateBoard(e);
                }
            });

            input.addEventListener('focus', (e) => highlightRelatedCells(e.target));
            input.addEventListener('click', (e) => highlightRelatedCells(e.target));

            rowDiv.appendChild(input);
        }
        boardDiv.appendChild(rowDiv);
    }
}

/**
 * Highlight same row, column, box and matching numbers.
 */
function highlightRelatedCells(input) {
    const boardDiv = document.getElementById('sudoku-board');
    const inputs = Array.from(boardDiv.getElementsByTagName('input'));

    inputs.forEach(inp => inp.classList.remove('highlight-related', 'same-number'));

    if (!input) return;

    const row = parseInt(input.dataset.row);
    const col = parseInt(input.dataset.col);
    const val = input.value;

    inputs.forEach(inp => {
        const r = parseInt(inp.dataset.row);
        const c = parseInt(inp.dataset.col);

        const sameRow = r === row;
        const sameCol = c === col;
        const sameBox = (Math.floor(r / 3) === Math.floor(row / 3)) && (Math.floor(c / 3) === Math.floor(col / 3));

        if (sameRow || sameCol || sameBox) {
            inp.classList.add('highlight-related');
        }

        if (val && inp.value === val) {
            inp.classList.add('same-number');
        }
    });
}

/**
 * Navigate board with arrow keys.
 */
function navigateBoard(e) {
    const row = parseInt(e.target.dataset.row);
    const col = parseInt(e.target.dataset.col);
    let newRow = row, newCol = col;

    if (e.key === 'ArrowUp') newRow = (row - 1 + SIZE) % SIZE;
    if (e.key === 'ArrowDown') newRow = (row + 1) % SIZE;
    if (e.key === 'ArrowLeft') newCol = (col - 1 + SIZE) % SIZE;
    if (e.key === 'ArrowRight') newCol = (col + 1) % SIZE;

    const boardDiv = document.getElementById('sudoku-board');
    const inputs = boardDiv.getElementsByTagName('input');
    const newIdx = newRow * SIZE + newCol;
    inputs[newIdx].focus();
}

/**
 * Validate a cell for duplicate entries.
 */
async function validateCell(input) {
    const row = parseInt(input.dataset.row);
    const col = parseInt(input.dataset.col);
    const value = parseInt(input.value) || 0;

    if (value === 0) {
        clearCellValidation(input);
        return;
    }

    input.classList.remove('incorrect');

    const board = getCurrentBoard();

    try {
        const res = await fetch('/validate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ row, col, value, board })
        });
        const data = await res.json();

        if (data.valid) {
            input.classList.remove('duplicate');
            input.classList.add('valid');
        } else {
            input.classList.remove('valid');
            input.classList.add('duplicate');
        }
        updateBoardDuplicates();
    } catch (err) {
        console.error('Validation error:', err);
    }
}

/**
 * Clear validation styling from a cell and update board duplicates.
 */
function clearCellValidation(input) {
    if (input) {
        input.classList.remove('valid', 'incorrect', 'duplicate');
    }
    updateBoardDuplicates();
}

/**
 * Re-evaluate duplicate entries across all cells on the board.
 * Highlights ALL cells involved in a duplicate conflict in red.
 */
function updateBoardDuplicates() {
    const board = getCurrentBoard();
    const boardDiv = document.getElementById('sudoku-board');
    const inputs = Array.from(boardDiv.getElementsByTagName('input'));

    // Clear duplicate class from all cells first
    inputs.forEach(inp => inp.classList.remove('duplicate'));

    // Re-check duplicates for every cell that has a value
    for (let i = 0; i < SIZE; i++) {
        for (let j = 0; j < SIZE; j++) {
            const idx = i * SIZE + j;
            const inp = inputs[idx];
            if (board[i][j] === 0) continue;

            const val = board[i][j];
            let isDup = false;

            // Check row
            for (let c = 0; c < SIZE; c++) {
                if (c !== j && board[i][c] === val) isDup = true;
            }
            // Check col
            for (let r = 0; r < SIZE; r++) {
                if (r !== i && board[r][j] === val) isDup = true;
            }
            // Check box
            const br = i - (i % 3);
            const bc = j - (j % 3);
            for (let r = br; r < br + 3; r++) {
                for (let c = bc; c < bc + 3; c++) {
                    if ((r !== i || c !== j) && board[r][c] === val) isDup = true;
                }
            }

            if (isDup) {
                inp.classList.add('duplicate');
                if (!inp.disabled) {
                    inp.classList.remove('valid');
                }
            }
        }
    }
}

/**
 * Render a puzzle onto the board.
 */
function renderPuzzle(puz) {
    puzzle = puz;
    createBoardElement();
    const boardDiv = document.getElementById('sudoku-board');
    const inputs = boardDiv.getElementsByTagName('input');

    for (let i = 0; i < SIZE; i++) {
        for (let j = 0; j < SIZE; j++) {
            const idx = i * SIZE + j;
            const val = puzzle[i][j];
            const inp = inputs[idx];

            inp.classList.remove(
                'prefilled',
                'hint',
                'valid',
                'incorrect',
                'duplicate',
                'highlight-related',
                'same-number'
            );

            if (val !== 0) {
                inp.value = val;
                inp.disabled = true;
                inp.classList.add('prefilled');
            } else {
                inp.value = '';
                inp.disabled = false;
            }
        }
    }

    hintedCells.clear();
    clearMessage();
}

/**
 * Get the current board state from inputs.
 */
function getCurrentBoard() {
    const boardDiv = document.getElementById('sudoku-board');
    const inputs = boardDiv.getElementsByTagName('input');
    const board = [];
    for (let i = 0; i < SIZE; i++) {
        board[i] = [];
        for (let j = 0; j < SIZE; j++) {
            const idx = i * SIZE + j;
            const val = inputs[idx].value;
            board[i][j] = val ? parseInt(val, 10) : 0;
        }
    }
    return board;
}

/**
 * Fetch a new puzzle from the server.
 */
async function newGame() {
    const difficulty = document.getElementById('difficulty').value;
    currentDifficulty = difficulty;
    completedGame = null;

    try {
        const res = await fetch(`/new?difficulty=${difficulty}`);
        const data = await res.json();

        if (data.error) {
            showMessage(data.error, 'error');
            return;
        }

        puzzle = data.puzzle;
        renderPuzzle(data.puzzle);
        startTimer();
        clearMessage();
    } catch (err) {
        showMessage('Failed to load puzzle', 'error');
        console.error('Error:', err);
    }
}

/**
 * Check solution and highlight incorrect cells.
 */
async function checkSolution() {
    const board = getCurrentBoard();

    try {
        const res = await fetch('/check', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ board })
        });
        const data = await res.json();

        const boardDiv = document.getElementById('sudoku-board');
        const inputs = boardDiv.getElementsByTagName('input');

        // Clear earlier feedback so every missing or wrong cell is visible.
        Array.from(inputs).forEach(inp => {
            inp.classList.remove(
                'incorrect',
                'duplicate',
                'valid',
                'highlight-related',
                'same-number'
            );
        });

        if (data.error) {
            showMessage(data.error, 'error');
            return;
        }

        const incorrect = new Set(data.incorrect.map(x => x[0] * SIZE + x[1]));

        if (incorrect.size === 0) {
            completedGame = {
                time: getElapsedTime(),
                hints: hintedCells.size,
                difficulty: currentDifficulty,
            };
            stopTimer();
            showCompletionModal(completedGame);
            showMessage('Puzzle solved! Save your score below.', 'success');
        } else {
            incorrect.forEach(idx => {
                inputs[idx].classList.add('incorrect');
            });
            const label = incorrect.size === 1 ? 'cell' : 'cells';
            showMessage(`${incorrect.size} missing or incorrect ${label} highlighted`, 'error');
        }
    } catch (err) {
        showMessage('Error checking solution', 'error');
        console.error('Error:', err);
    }
}

/**
 * Get a hint from the server.
 */
async function getHint() {
    const board = getCurrentBoard();

    try {
        const res = await fetch('/hint', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ board })
        });
        const data = await res.json();

        if (data.error) {
            showMessage(data.error, 'warning');
            return;
        }

        const boardDiv = document.getElementById('sudoku-board');
        const inputs = boardDiv.getElementsByTagName('input');
        const idx = data.row * SIZE + data.col;
        const inp = inputs[idx];

        inp.value = data.value;
        inp.disabled = true;
        inp.classList.remove('valid', 'incorrect', 'duplicate');
        inp.classList.add('hint');
        hintedCells.add(idx);

        // Clear duplicate and error styling across non-disabled cells
        Array.from(inputs).forEach(inputEl => {
            if (!inputEl.disabled || inputEl === inp) {
                inputEl.classList.remove('duplicate', 'incorrect');
            }
        });

        updateBoardDuplicates();

        showMessage(`Hint: Row ${data.row + 1}, Column ${data.col + 1} = ${data.value}`, 'success');
    } catch (err) {
        showMessage('Failed to get hint', 'error');
        console.error('Error:', err);
    }
}

/**
 * Display a message to the user.
 */
function showMessage(text, type = 'error') {
    const msg = document.getElementById('message');
    msg.textContent = text;
    msg.className = type;
}

/**
 * Clear message.
 */
function clearMessage() {
    document.getElementById('message').textContent = '';
    document.getElementById('message').className = '';
}

/**
 * Show completion modal for a finished game.
 */
function showCompletionModal(game) {
    document.getElementById('modal-time').textContent =
        `Time: ${formatTime(game.time)} | Hints Used: ${game.hints}`;
    document.getElementById('completion-modal').classList.remove('hidden');
    document.getElementById('player-name').focus();
}

/**
 * Hide completion modal.
 */
function hideCompletionModal() {
    document.getElementById('completion-modal').classList.add('hidden');
}

/**
 * Read valid leaderboard entries from localStorage.
 */
function getLeaderboard() {
    try {
        const rawScores = localStorage.getItem(LEADERBOARD_KEY);
        if (!rawScores) {
            return [];
        }

        const parsedScores = JSON.parse(rawScores);
        if (!Array.isArray(parsedScores)) {
            return [];
        }

        return parsedScores
            .filter(score => score && typeof score.name === 'string' && Number.isFinite(Number(score.time)))
            .map(score => ({
                name: score.name,
                time: Number(score.time),
                hints: Number.isFinite(Number(score.hints)) ? Number(score.hints) : 0,
                difficulty: typeof score.difficulty === 'string' ? score.difficulty : 'medium',
                date: typeof score.date === 'string' ? score.date : '',
            }));
    } catch (err) {
        console.warn('Unable to read saved scores:', err);
        return [];
    }
}

/**
 * Persist leaderboard scores and report whether the write succeeded.
 */
function saveLeaderboard(leaderboard) {
    try {
        localStorage.setItem(LEADERBOARD_KEY, JSON.stringify(leaderboard));
        return true;
    } catch (err) {
        console.error('Unable to save score:', err);
        showMessage('Unable to save your score in this browser', 'error');
        return false;
    }
}

/**
 * Save the completed game to the local Top 10 leaderboard.
 */
function saveScore() {
    const nameInput = document.getElementById('player-name');
    const name = nameInput.value.trim();
    if (!name) {
        showMessage('Enter a player name before saving your score', 'warning');
        nameInput.focus();
        return;
    }

    if (!completedGame) {
        showMessage('Complete a puzzle before saving a score', 'error');
        return;
    }

    const score = {
        name: name.slice(0, 20),
        time: completedGame.time,
        hints: completedGame.hints,
        difficulty: completedGame.difficulty,
        date: new Date().toISOString(),
    };

    let leaderboard = getLeaderboard();
    leaderboard.push(score);
    leaderboard.sort((a, b) => a.time - b.time || a.date.localeCompare(b.date));
    leaderboard = leaderboard.slice(0, 10);

    if (!saveLeaderboard(leaderboard)) {
        return;
    }

    updateLeaderboard(leaderboard);
    hideCompletionModal();
    nameInput.value = '';
    completedGame = null;
    newGame();
}

/**
 * Update leaderboard display without inserting stored values as HTML.
 */
function updateLeaderboard(leaderboard = getLeaderboard()) {
    const tbody = document.getElementById('leaderboard-body');
    tbody.replaceChildren();

    if (leaderboard.length === 0) {
        const row = document.createElement('tr');
        const cell = document.createElement('td');
        cell.colSpan = 5;
        cell.className = 'no-scores';
        cell.textContent = 'No scores yet. Complete a puzzle!';
        row.appendChild(cell);
        tbody.appendChild(row);
        return;
    }

    leaderboard.forEach((score, idx) => {
        const row = document.createElement('tr');
        const values = [
            idx + 1,
            score.name,
            formatTime(score.time),
            score.hints,
            score.difficulty,
        ];

        values.forEach(value => {
            const cell = document.createElement('td');
            cell.textContent = String(value);
            row.appendChild(cell);
        });
        tbody.appendChild(row);
    });
}

/**
 * Clear leaderboard.
 */
function clearLeaderboard() {
    if (confirm('Are you sure you want to clear all scores?')) {
        try {
            localStorage.removeItem(LEADERBOARD_KEY);
            updateLeaderboard([]);
        } catch (err) {
            console.error('Unable to clear scores:', err);
            showMessage('Unable to clear saved scores in this browser', 'error');
        }
    }
}

/**
 * Initialize the game.
 */
window.addEventListener('load', () => {
    initDarkMode();
    document.getElementById('dark-mode-toggle').addEventListener('click', toggleDarkMode);
    document.getElementById('new-game').addEventListener('click', newGame);
    document.getElementById('check-solution').addEventListener('click', checkSolution);
    document.getElementById('hint-btn').addEventListener('click', getHint);
    document.getElementById('clear-leaderboard').addEventListener('click', clearLeaderboard);
    document.getElementById('save-score').addEventListener('click', saveScore);
    document.getElementById('close-modal').addEventListener('click', () => {
        hideCompletionModal();
        newGame();
    });
    document.getElementById('player-name').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            saveScore();
        }
    });

    updateLeaderboard();
    newGame();
});

