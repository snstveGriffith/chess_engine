## Run with: python -m unittest test_board
## Perft counts every position reachable in N moves and compares with known totals:
## https://www.chessprogramming.org/Perft_Results
import unittest

from board import Board
from search import best_move

FEN_PIECES = {'p': 1, 'n': 2, 'b': 3, 'r': 4, 'q': 5, 'k': 6}


def from_fen(fen):
    ## Returns (board, side to move)
    placement, side, castling, en_passant = fen.split()[:4]
    board = Board()
    board.state = []
    for fen_row in placement.split('/'):
        row = []
        for ch in fen_row:
            if ch.isdigit():
                row += [0] * int(ch)
            else:
                row.append(FEN_PIECES[ch.lower()] * (1 if ch.isupper() else -1))
        board.state.append(row)
    board.castling = set(castling) - {'-'}
    board.en_passant = None if en_passant == '-' else (8 - int(en_passant[1]), ord(en_passant[0]) - ord('a'))
    return board, 1 if side == 'w' else -1


def perft(board, team, depth):
    if depth == 0:
        return 1
    total = 0
    for move in board.get_all_legal_moves(team):
        child = board.copy()
        child.move_piece(*move)
        total += perft(child, -team, depth - 1)
    return total


class PerftTest(unittest.TestCase):
    def check(self, fen, expected):
        board, team = from_fen(fen)
        for depth, count in enumerate(expected, start=1):
            self.assertEqual(perft(board, team, depth), count, f"depth {depth}")

    def test_start_position(self):
        self.check("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq -", [20, 400, 8902])

    def test_kiwipete(self):  ## castling, en passant, pins, promotions
        self.check("r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq -", [48, 2039])

    def test_endgame(self):  ## en passant pins along a rank
        self.check("8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - -", [14, 191, 2812])

    def test_promotions(self):
        self.check("r3k2r/Pppp1ppp/1b3nbN/nP6/BBP1P3/q4N2/Pp1P2PP/R2Q1RK1 w kq -", [6, 264, 9467])


class RulesTest(unittest.TestCase):
    def test_pawn_cannot_jump_over_a_piece(self):
        board = Board()
        board.state[5][4] = -2  ## black knight on e3
        self.assertEqual(board.get_legal_moves(6, 4), [])

    def test_castling_right_lost_when_rook_is_captured(self):
        board, _ = from_fen("4k2r/8/8/8/8/8/8/R3K2R b KQk -")
        board.move_piece(0, 7, 7, 7)  ## black rook takes h1
        self.assertNotIn('K', board.castling)
        board.state[7][7] = 4  ## another white rook ends up on h1: still no kingside castling
        self.assertNotIn((7, 6, None), board.get_legal_moves(7, 4))

    def test_checkmate_and_draws(self):
        board, team = from_fen("7k/6Q1/6K1/8/8/8/8/8 b - -")
        self.assertEqual(board.check_for_win(team), 1)
        board, team = from_fen("7k/8/6QK/8/8/8/8/8 b - -")
        self.assertEqual(board.check_for_win(team), 0)  ## stalemate
        board, team = from_fen("7k/8/7K/8/8/8/8/N7 b - -")
        self.assertEqual(board.check_for_win(team), 0)  ## insufficient material

    def test_engine_finds_mate_in_one(self):
        board, team = from_fen("6k1/5ppp/8/8/8/8/8/R5K1 w - -")
        self.assertEqual(best_move(board, team, 2), (7, 0, 0, 0, None))  ## Ra8#


if __name__ == '__main__':
    unittest.main()
