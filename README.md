# chess_engine

A small chess engine in Python with a pygame board. You play white, the computer plays black.

Fork of [commonLuke/chess_engine](https://github.com/commonLuke/chess_engine) with rule fixes, a faster search and tests.

## Installation

Run the following commands in a terminal:

```bash
git clone https://github.com/snstveGriffith/chess_engine.git
cd chess_engine
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python game.py
```

On macOS the command outside a virtual environment is `python3`, not `python`.
If `pygame` fails to install on a recent Python version, `pip install pygame-ce` works the same way.

## How it works

| File | What it does |
|---|---|
| `board.py` | Board, move generation (castling, en passant, promotion), check, checkmate and draws |
| `evaluate.py` | Scores a position: material, piece placement, doubled pawns, king safety |
| `search.py` | Negamax with alpha-beta pruning, move ordering and a capture-only quiescence search |
| `game.py` | The pygame window: clicks, promotion choice, result banner |
| `test_board.py` | Perft and rules tests: `python -m unittest test_board` |

Change `CPU_DEPTH` in `game.py` to make the computer stronger (and slower).
