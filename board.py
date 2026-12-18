# PIECES
# 0 = empty
# 1 pawn, 2 knight, 3 bishop, 4 rook, 5 queen, 6 king
# positive = white, negative = black
#
# Row 0 is black's back rank, row 7 is white's back rank.
# A move is (new_row, new_col, promotion_piece) for one piece,
# or (row, col, new_row, new_col, promotion_piece) in get_all_legal_moves.

KNIGHT_STEPS = ((2, 1), (2, -1), (-2, 1), (-2, -1), (1, 2), (1, -2), (-1, 2), (-1, -2))
KING_STEPS = ((1, 1), (1, 0), (1, -1), (0, 1), (0, -1), (-1, 1), (-1, 0), (-1, -1))
DIAGONALS = ((1, 1), (1, -1), (-1, 1), (-1, -1))
STRAIGHTS = ((1, 0), (-1, 0), (0, 1), (0, -1))
SLIDES = {3: DIAGONALS, 4: STRAIGHTS, 5: DIAGONALS + STRAIGHTS}

## Castling rights lost when a piece moves from, or is captured on, these squares
CASTLING_SQUARES = {
    (7, 4): {'K', 'Q'}, (7, 7): {'K'}, (7, 0): {'Q'},
    (0, 4): {'k', 'q'}, (0, 7): {'k'}, (0, 0): {'q'},
}

START = [[-4, -2, -3, -5, -6, -3, -2, -4],
         [-1, -1, -1, -1, -1, -1, -1, -1],
         [ 0,  0,  0,  0,  0,  0,  0,  0],
         [ 0,  0,  0,  0,  0,  0,  0,  0],
         [ 0,  0,  0,  0,  0,  0,  0,  0],
         [ 0,  0,  0,  0,  0,  0,  0,  0],
         [ 1,  1,  1,  1,  1,  1,  1,  1],
         [ 4,  2,  3,  5,  6,  3,  2,  4]]


def on_board(row, col):
    return 0 <= row < 8 and 0 <= col < 8


class Board:
    def __init__(self):
        self.state = [r[:] for r in START]
        self.castling = {'K', 'Q', 'k', 'q'}  ## K/Q = white kingside/queenside, k/q = black
        self.en_passant = None  ## square a pawn skipped over on the last move
        self.halfmoves = 0      ## moves since the last capture or pawn move (50-move rule)

    def copy(self):
        board = Board.__new__(Board)
        board.state = [r[:] for r in self.state]
        board.castling = set(self.castling)
        board.en_passant = self.en_passant
        board.halfmoves = self.halfmoves
        return board

    def key(self):
        ## Identifies a position, for threefold repetition
        return tuple(map(tuple, self.state)), frozenset(self.castling), self.en_passant

    def move_piece(self, row, col, new_row, new_col, promotion_piece=None):
        s = self.state
        piece = s[row][col]
        team = 1 if piece > 0 else -1
        captured = s[new_row][new_col]

        if abs(piece) == 1 and (new_row, new_col) == self.en_passant:  ## EN PASSANT
            captured = s[row][new_col]
            s[row][new_col] = 0

        if abs(piece) == 6 and abs(new_col - col) == 2:  ## CASTLING: move the rook too
            rook_col, rook_new_col = (7, 5) if new_col == 6 else (0, 3)
            s[row][rook_new_col] = s[row][rook_col]
            s[row][rook_col] = 0

        s[row][col] = 0
        s[new_row][new_col] = promotion_piece * team if promotion_piece else piece

        if abs(piece) == 1 and abs(new_row - row) == 2:
            self.en_passant = ((row + new_row) // 2, col)
        else:
            self.en_passant = None

        self.castling -= CASTLING_SQUARES.get((row, col), set())
        self.castling -= CASTLING_SQUARES.get((new_row, new_col), set())

        self.halfmoves = 0 if abs(piece) == 1 or captured else self.halfmoves + 1

    def is_attacked(self, row, col, by):
        ## Is (row, col) attacked by team `by`?
        s = self.state

        pawn_row = row + by  ## white pawns attack upwards, black pawns downwards
        for dc in (-1, 1):
            if on_board(pawn_row, col + dc) and s[pawn_row][col + dc] == by:
                return True

        for steps, piece in ((KNIGHT_STEPS, 2), (KING_STEPS, 6)):
            for dr, dc in steps:
                r, c = row + dr, col + dc
                if on_board(r, c) and s[r][c] == piece * by:
                    return True

        for directions, pieces in ((DIAGONALS, (3, 5)), (STRAIGHTS, (4, 5))):
            for dr, dc in directions:
                r, c = row + dr, col + dc
                while on_board(r, c):
                    p = s[r][c]
                    if p != 0:
                        if p * by > 0 and abs(p) in pieces:
                            return True
                        break
                    r += dr
                    c += dc
        return False

    def king_pos(self, team):
        for r in range(8):
            for c in range(8):
                if self.state[r][c] == 6 * team:
                    return r, c

    def in_check(self, team):
        return self.is_attacked(*self.king_pos(team), -team)

    def pseudo_legal_moves(self, row, col):
        ## Moves that follow how the piece moves, ignoring whether they leave the king in check
        s = self.state
        piece = s[row][col]
        team = 1 if piece > 0 else -1
        kind = abs(piece)
        moves = []

        if kind == 1:  ## PAWN
            forward = row - team
            targets = []
            if s[forward][col] == 0:
                targets.append((forward, col))
                start_row = 6 if team == 1 else 1
                if row == start_row and s[forward - team][col] == 0:
                    targets.append((forward - team, col))
            en_passant_row = 2 if team == 1 else 5
            for c in (col - 1, col + 1):
                if on_board(forward, c):
                    if s[forward][c] * team < 0 or (forward, c) == self.en_passant == (en_passant_row, c):
                        targets.append((forward, c))
            last_row = 0 if team == 1 else 7
            for r, c in targets:
                if r == last_row:
                    moves += [(r, c, p) for p in (5, 4, 3, 2)]  ## promote to queen, rook, bishop or knight
                else:
                    moves.append((r, c, None))

        elif kind in (2, 6):  ## KNIGHT, KING
            for dr, dc in KNIGHT_STEPS if kind == 2 else KING_STEPS:
                r, c = row + dr, col + dc
                if on_board(r, c) and s[r][c] * team <= 0:
                    moves.append((r, c, None))

        else:  ## BISHOP, ROOK, QUEEN
            for dr, dc in SLIDES[kind]:
                r, c = row + dr, col + dc
                while on_board(r, c) and s[r][c] * team <= 0:
                    moves.append((r, c, None))
                    if s[r][c] != 0:
                        break
                    r += dr
                    c += dc

        if kind == 6:  ## CASTLING: not out of, through, or into check (into is checked in get_legal_moves)
            home = 7 if team == 1 else 0
            kingside, queenside = ('K', 'Q') if team == 1 else ('k', 'q')
            if (row, col) == (home, 4) and not self.is_attacked(home, 4, -team):
                if kingside in self.castling and s[home][5] == s[home][6] == 0 \
                        and not self.is_attacked(home, 5, -team):
                    moves.append((home, 6, None))
                if queenside in self.castling and s[home][1] == s[home][2] == s[home][3] == 0 \
                        and not self.is_attacked(home, 3, -team):
                    moves.append((home, 2, None))

        return moves

    def get_legal_moves(self, row, col, captures_only=False):
        team = 1 if self.state[row][col] > 0 else -1
        legal_moves = []
        for move in self.pseudo_legal_moves(row, col):
            if captures_only and not self.is_capture(row, col, move):
                continue
            child = self.copy()
            child.move_piece(row, col, *move)
            if not child.in_check(team):
                legal_moves.append(move)
        return legal_moves

    def is_capture(self, row, col, move):
        new_row, new_col, promotion_piece = move
        return (self.state[new_row][new_col] != 0 or promotion_piece is not None
                or (abs(self.state[row][col]) == 1 and new_col != col))

    def get_all_legal_moves(self, team, captures_only=False):
        all_legal_moves = []
        for row in range(8):
            for col in range(8):
                if self.state[row][col] * team > 0:
                    for move in self.get_legal_moves(row, col, captures_only):
                        all_legal_moves.append((row, col) + move)
        return all_legal_moves

    def insufficient_material(self):
        ## Only kings, or kings and a single knight or bishop
        others = [abs(p) for r in self.state for p in r if p != 0 and abs(p) != 6]
        return others in ([], [2], [3])

    def check_for_win(self, team):
        ## team = side to move. Returns 1 (white wins), -1 (black wins), 0 (draw) or None (game goes on)
        if not self.get_all_legal_moves(team):
            return -team if self.in_check(team) else 0
        if self.halfmoves >= 100 or self.insufficient_material():
            return 0
        return None
