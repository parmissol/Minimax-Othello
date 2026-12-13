"""Stronger Othello AI using Minimax, Alpha-Beta Pruning, Move Ordering, and Heuristics."""

import time
from base_ai import BaseAI
from board import EMPTY, SIZE, Board

INF = float("inf")

CORNERS = {(0, 0), (0, SIZE - 1), (SIZE - 1, 0), (SIZE - 1, SIZE - 1)}

# Maps each X-square or C-square to its associated corner so we only penalize
# risky adjacency when that specific corner is still empty.
ADJACENT_TO_CORNER = {
    (1, 1): (0, 0), (0, 1): (0, 0), (1, 0): (0, 0),
    (1, 6): (0, 7), (0, 6): (0, 7), (1, 7): (0, 7),
    (6, 1): (7, 0), (6, 0): (7, 0), (7, 1): (7, 0),
    (6, 6): (7, 7), (6, 7): (7, 7), (7, 6): (7, 7),
}


class StudentAI(BaseAI):
    def __init__(self, player_id: int):
        super().__init__(player_id)  
        self.name = "white"
        self.max_depth = 4
        self.time_budget = 3.5  
        self.use_alpha_beta = True

    def _opponent_id(self) -> int:
        return 2 if self.player_id == 1 else 1

    def _empty_count(self, board: Board) -> int:
        return sum(row.count(EMPTY) for row in board.grid)

    def _ordered_moves(self, board: Board, legal_moves: list) -> list:
        
        def move_priority(move: tuple[int, int]) -> int:
            r, c = move
            if (r, c) in CORNERS:
                return 100
            corner = ADJACENT_TO_CORNER.get((r, c))
            if corner is not None and board.grid[corner[0]][corner[1]] == EMPTY:
                return -50  
            
            if r in (0, SIZE - 1) or c in (0, SIZE - 1):
                return 15
            return 0

        return sorted(legal_moves, key=move_priority, reverse=True)

    def _evaluate(self, board: Board):
        me = self.player_id
        opp = self._opponent_id()

        if board.game_over():
            if board.winner == me:
                return 100000.0
            if board.winner == opp:
                return -100000.0
            return 0.0

        base_score = float(board.evaluate(me))

        empties = self._empty_count(board)
        endgame_factor = (64 - empties) / 64.0 

        adj_penalty = 0.0
        for sq, corner in ADJACENT_TO_CORNER.items():
            if board.grid[corner[0]][corner[1]] == EMPTY:
                occupant = board.grid[sq[0]][sq[1]]
                if occupant == me:
                    adj_penalty -= 12.0
                elif occupant == opp:
                    adj_penalty += 12.0

        my_moves = len(board.legal_moves(me))
        opp_moves = len(board.legal_moves(opp))
        mobility_bonus = (1.0 - 0.5 * endgame_factor) * 3.0 * (my_moves - opp_moves)

        black_cnt, white_cnt = board.score()
        my_discs = black_cnt if me == 1 else white_cnt
        opp_discs = white_cnt if me == 1 else black_cnt
        disc_bonus = (0.5 + 2.5 * endgame_factor) * (my_discs - opp_discs)

        return base_score + adj_penalty + mobility_bonus + disc_bonus

    def minimax(self, board: Board, depth: int, deadline: float | None = None) -> float:
        if depth <= 0 or board.game_over():
            return self._evaluate(board)
        if deadline is not None and time.perf_counter() >= deadline:
            return self._evaluate(board)

        moves = self._ordered_moves(board, board.legal_moves())
        if not moves:
            return self._evaluate(board)

        maximizing = board.turn == self.player_id
        if maximizing:
            best = -INF
            for move in moves:
                if deadline is not None and time.perf_counter() >= deadline:
                    break
                nxt = board.copy()
                nxt.move(move)
                val = self.minimax(nxt, depth - 1, deadline)
                if val > best:
                    best = val
            return best if best != -INF else self._evaluate(board)

        best = INF
        for move in moves:
            if deadline is not None and time.perf_counter() >= deadline:
                break
            nxt = board.copy()
            nxt.move(move)
            val = self.minimax(nxt, depth - 1, deadline)
            if val < best:
                best = val
        return best if best != INF else self._evaluate(board)

    def alphabeta(
        self,
        board: Board,
        depth: int,
        alpha: float = -INF,
        beta: float = INF,
        deadline: float | None = None,
    ):
        if depth <= 0 or board.game_over():
            return self._evaluate(board)
        if deadline is not None and time.perf_counter() >= deadline:
            return self._evaluate(board)
        moves = self._ordered_moves(board, board.legal_moves())
        if not moves:
            return self._evaluate(board)
        maximizing = board.turn == self.player_id
        if maximizing:
            value = -INF
            for move in moves:
                if deadline is not None and time.perf_counter() >= deadline:
                    break
                nxt = board.copy()
                nxt.move(move)
                val = self.alphabeta(nxt, depth - 1, alpha, beta, deadline)
                if val > value:
                    value = val
                if value > alpha:
                    alpha = value
                if beta <= alpha:
                    break
            return value if value != -INF else self._evaluate(board)
        value = INF
        for move in moves:
            if deadline is not None and time.perf_counter() >= deadline:
                break
            nxt = board.copy()
            nxt.move(move)
            val = self.alphabeta(nxt, depth - 1, alpha, beta, deadline)
            if val < value:
                value = val
            if value < beta:
                beta = value
            if beta <= alpha:
                break
        return value if value != INF else self._evaluate(board)

    def _search_root_at_depth(
        self, board: Board, ordered_moves: list, depth: int, deadline: float):
        best_move = ordered_moves[0]
        best_score = -INF
        completed = True

        for move in ordered_moves:
            if time.perf_counter() >= deadline:
                completed = False
                break
            nxt = board.copy()
            nxt.move(move)
            if self.use_alpha_beta:
                score = self.alphabeta(nxt, depth - 1, -INF, INF, deadline)
            else:
                score = self.minimax(nxt, depth - 1, deadline)
            if score > best_score:
                best_score = score
                best_move = move
        return best_move, best_score, completed

    def choose_move(self, board: Board, legal_moves: list):
        if not legal_moves:
            return None
        if len(legal_moves) == 1:
            return legal_moves[0]

        ordered = self._ordered_moves(board, list(legal_moves))
        best_move = ordered[0]
        deadline = time.perf_counter() + self.time_budget


        for d in range(1, self.max_depth + 1):
            if time.perf_counter() >= deadline:
                break
            candidate_move, _, completed = self._search_root_at_depth(
                board, ordered, d, deadline
            )
            if completed:
                best_move = candidate_move
            else:
                if d == 1:
                    best_move = candidate_move
                break

        return best_move