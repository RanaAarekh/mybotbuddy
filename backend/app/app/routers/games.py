from fastapi import APIRouter
from ..models.schemas import GameListItem, GameMove, GameState

router = APIRouter(prefix="/api", tags=["games"])

GAMES = [
    GameListItem(id="guess-number", name="Guess the Number", description="Bot picks 1–100; you guess."),
    GameListItem(id="zero-kata", name="Zero Kata (Tic-Tac-Toe)", description="You (X) vs AI (O)."),
]

WIN = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]

def _winner(board):
    for a,b,c in WIN:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]
    if all(cell is not None for cell in board):
        return "tie"
    return None

def _best_ai_move(board, ai='O', human='X'):
    # 1) win if possible
    for i in range(9):
        if board[i] is None:
            tmp = board[:]; tmp[i] = ai
            if _winner(tmp) == ai: 
                return i
    # 2) block human win
    for i in range(9):
        if board[i] is None:
            tmp = board[:]; tmp[i] = human
            if _winner(tmp) == human: 
                return i
    # 3) center > corners > sides
    if board[4] is None: 
        return 4
    for i in [0,2,6,8]:
        if board[i] is None: 
            return i
    for i in [1,3,5,7]:
        if board[i] is None: 
            return i
    return None

@router.get("/games", response_model=list[GameListItem])
async def list_games():
    return GAMES

@router.post("/games/play", response_model=GameState)
async def play(move: GameMove):
    if move.game_id == "guess-number":
        state = move.state or {}
        target = state.get("target")
        if not target:
            import random
            target = random.randint(1, 100); state["target"] = target
        guess = int(move.input)
        if guess == target:
            return GameState(game_id="guess-number", state=state, output="🎉 Correct!", done=True)
        hint = "higher" if guess < target else "lower"
        return GameState(game_id="guess-number", state=state, output=f"Try {hint}.", done=False)

    if move.game_id == "zero-kata":
        state = move.state or {"board": [None]*9, "turn": "X", "done": False}
        board = state["board"]

        if state.get("done"):
            who = _winner(board)
            msg = "Tie" if who == "tie" else f"Winner: {who}"
            return GameState(game_id="zero-kata", state=state, output=msg, done=True)

        # user's move (X)
        i = int(move.input)
        if 0 <= i <= 8 and board[i] is None and state["turn"] == "X":
            board[i] = "X"
            state["turn"] = "O"

        w = _winner(board)
        if w:
            state["done"] = True
            msg = "Tie" if w == "tie" else f"Winner: {w}"
            return GameState(game_id="zero-kata", state=state, output=msg, done=True)

        # AI move (O)
        if state["turn"] == "O":
            j = _best_ai_move(board, ai="O", human="X")
            if j is not None:
                board[j] = "O"
                state["turn"] = "X"

        w = _winner(board)
        if w:
            state["done"] = True
            msg = "Tie" if w == "tie" else f"Winner: {w}"
            return GameState(game_id="zero-kata", state=state, output=msg, done=True)

        return GameState(game_id="zero-kata", state=state, output=f"Turn: {state['turn']}", done=False)

    return GameState(game_id=move.game_id, state=move.state or {}, output="Unknown game.", done=True)
