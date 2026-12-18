from evaluate import evaluate, PIECE_VALUES

MATE = 1000
QUIESCENCE_DEPTH = 4  ## how many captures deep to keep looking after the main search ends


def move_order_score(board, move):
    ## Try promotions and captures of valuable pieces first: alpha-beta prunes more
    row, col, new_row, new_col, promotion_piece = move
    score = 100 if promotion_piece else 0
    return score + PIECE_VALUES.get(abs(board.state[new_row][new_col]), 0) * 10


def quiescence(board, team, alpha, beta, depth=QUIESCENCE_DEPTH):
    ## Keep searching captures only, so the engine doesn't stop right before a recapture
    stand_pat = team * evaluate(board)
    if stand_pat >= beta or depth == 0:
        return stand_pat
    alpha = max(alpha, stand_pat)

    captures = board.get_all_legal_moves(team, captures_only=True)
    captures.sort(key=lambda m: move_order_score(board, m), reverse=True)
    for move in captures:
        child = board.copy()
        child.move_piece(*move)
        score = -quiescence(child, -team, -beta, -alpha, depth - 1)
        if score >= beta:
            return score
        alpha = max(alpha, score)
    return alpha


def negamax(board, team, depth, alpha=-99999, beta=99999):
    ## Score from the point of view of `team` (1 = white, -1 = black), and the best move
    if depth == 0:
        return quiescence(board, team, alpha, beta), None

    moves = board.get_all_legal_moves(team)
    if not moves:
        ## Checkmate (a faster mate scores higher) or stalemate
        return (-MATE - depth if board.in_check(team) else 0), None

    moves.sort(key=lambda m: move_order_score(board, m), reverse=True)
    best_score, best_move = None, None
    for move in moves:
        child = board.copy()
        child.move_piece(*move)
        score = -negamax(child, -team, depth - 1, -beta, -alpha)[0]
        if best_score is None or score > best_score:
            best_score, best_move = score, move
        alpha = max(alpha, score)
        if alpha >= beta:
            break
    return best_score, best_move


def best_move(board, team, depth):
    return negamax(board, team, depth)[1]
