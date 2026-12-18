# chess_engine

A small chess engine in Python with a pygame board. You play white, the computer plays black.

## Installation

Run the following commands in a terminal:

```bash
git clone https://github.com/commonLuke/chess_engine.git
cd chess_engine
pip install -r requirements.txt
python game.py
```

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
