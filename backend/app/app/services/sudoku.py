import random
from typing import List

Grid = List[List[int]]  # 9x9, zeros = blanks

def _pattern(r, c):  # base pattern for a valid solved grid
    return (3*(r % 3) + r // 3 + c) % 9

def _shuffle(s):     # return a shuffled copy
    return random.sample(s, len(s))

def _solved_board() -> Grid:
    rBase = range(3)
    rows  = [g*3 + r for g in _shuffle(list(rBase)) for r in _shuffle(list(rBase))]
    cols  = [g*3 + c for g in _shuffle(list(rBase)) for c in _shuffle(list(rBase))]
    nums  = _shuffle(list(range(1, 10)))
    return [[nums[_pattern(r, c)] for c in cols] for r in rows]

def new_puzzle(difficulty: str = "easy") -> Grid:
    """
    Generate a new Sudoku puzzle by removing cells from a solved board.
    Difficulty controls how many blanks we make.
    """
    difficulty = difficulty.lower()
    blanks = {"easy": 36, "medium": 45, "hard": 54}.get(difficulty, 36)  # out of 81
    grid = _solved_board()
    cells = [(r, c) for r in range(9) for c in range(9)]
    for (r, c) in random.sample(cells, blanks):
        grid[r][c] = 0
    return grid

def is_valid(grid: Grid) -> tuple[bool, str]:
    """
    Validate current grid (ignoring zeros).
    Returns (True, "OK") if no rule is violated.
    """
    # Rows
    for r in range(9):
        seen = set()
        for c in range(9):
            v = grid[r][c]
            if v == 0: 
                continue
            if v < 1 or v > 9:
                return False, f"Invalid number {v} at row {r+1}, col {c+1}"
            if v in seen:
                return False, f"Duplicate {v} in row {r+1}"
            seen.add(v)
    # Cols
    for c in range(9):
        seen = set()
        for r in range(9):
            v = grid[r][c]
            if v == 0: 
                continue
            if v in seen:
                return False, f"Duplicate {v} in column {c+1}"
            seen.add(v)
    # 3x3 boxes
    for br in range(0, 9, 3):
        for bc in range(0, 9, 3):
            seen = set()
            for r in range(br, br+3):
                for c in range(bc, bc+3):
                    v = grid[r][c]
                    if v == 0:
                        continue
                    if v in seen:
                        return False, f"Duplicate {v} in 3x3 box starting at ({br+1},{bc+1})"
                    seen.add(v)
    return True, "OK"
