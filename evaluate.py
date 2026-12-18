## PIECE VALUES
## pawn(1) = 1, knight(2) = 3, bishop(3) = 3, rook(4) = 5, queen(5) = 9
PIECE_VALUES = {1: 1, 2: 3, 3: 3, 4: 5, 5: 9, 6: 0}

## Bonus by ring: 0 = the 4 center squares, 1 = the ring around them, 2 = next ring, 3 = edge
KNIGHT_RING_BONUS = (0.5, 0.25, -0.25, -0.5)
BISHOP_RING_BONUS = (0.5, 0.25, 0, 0)

## King safety on the back rank, by column
KING_SAFETY = {1: 0.25, 2: 0.75, 6: 0.75, 7: 0.25}


def ring(row, col):
    return int(max(abs(row - 3.5), abs(col - 3.5)))


def evaluate(board):
    ## Positive = good for white, negative = good for black
    s = board.state
    score = 0

    for row in range(8):
        for col in range(8):
            p = s[row][col]
            if p == 0:
                continue
            team = 1 if p > 0 else -1
            kind = abs(p)
            score += PIECE_VALUES[kind] * team

            if kind == 1:  ## DOUBLED PAWNS: penalty for a friendly pawn right behind
                behind = row + team
                if 0 <= behind <= 7 and s[behind][col] == p:
                    score -= 0.5 * team
            elif kind == 2:
                score += KNIGHT_RING_BONUS[ring(row, col)] * team
            elif kind == 3:
                score += BISHOP_RING_BONUS[ring(row, col)] * team
            elif kind == 6:
                home = 7 if team == 1 else 0
                if row == home:
                    score += KING_SAFETY.get(col, 0) * team

    return score
