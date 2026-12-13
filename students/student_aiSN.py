
from base_ai import BaseAI
from board import Board




#use iterative deepening to use the best depth 
import time

class SearchTimeout(Exception):
    pass




# the most valuable and game changing discs on the board 
corners = [
    (0, 0),
    (0, 7),
    (7, 0),
    (7, 7)
]

CORNER_RISK = {

    (0, 0): [
        ((1, 1), 50),
        ((0, 1), 25),
        ((1, 0), 25)
    ],

    (0, 7): [
        ((1, 6), 50),
        ((0, 6), 25),
        ((1, 7), 25)
    ],

    (7, 0): [
        ((6, 1), 50),
        ((7, 1), 25),
        ((6, 0), 25)
    ],

    (7, 7): [
        ((6, 6), 50),
        ((7, 6), 25),
        ((6, 7), 25)
    ]

}


class StudentAI(BaseAI):

    def __init__(self, player_id: int):
        super().__init__(player_id)
        self.name = "SangDel"
        self.search_depth = 4
        self.nodes_visited = 0
        self.time_budget = 3.2
        self.last_completed_depth = 0
        self.deadline = None
        self.corners = [(0, 0), (0, 7), (7, 0), (7, 7)]
        self.corner_adjacent = [(1, 0), (0, 1), (1, 1),
                                (1, 7), (0, 6), (1, 6),
                                (6, 0), (7, 1), (6, 1),
                                (6, 7), (7, 6), (6, 6)]
        self.SIZE = 8
        self.P1 = 1
        self.P2 = 2
        
    
    # def advanced_evaluate(self, board: Board, player : int) -> int:
    #     opp = self.P2 if player == self.P1 else self.P1
    #     if board.game_over():
    #         if board.winner == player:
    #             return 10000
    #         elif board.winner == opp:
    #             return -10000
    #         else:
    #             return 0
    #     mine = sum(row.count(player) for row in board.grid)
    #     theirs = sum(row.count(opp) for row in board.grid)
    #     total_discs = mine + theirs
    #     score = mine - theirs
    #     for r, c in self.corners:
    #         if board.grid[r][c] == player:
    #             score += 25
    #         elif board.grid[r][c] == opp:
    #             score -= 25
    #     player_moves = len(board.legal_moves(player))
    #     opp_moves = len(board.legal_moves(opp))
    #     if total_discs < 46:
    #         score += 2 * (player_moves - opp_moves)
    #     else:
    #         score -= 2 * (player_moves - opp_moves)
    #     return score
    
    
    
    def _evaluate(self, board):
        me = self.player_id
        opp = 3 - me
        # Terminal positions
        if board.game_over():
            black, white = board.score()
            mine = black if me == 1 else white
            theirs = white if me == 1 else black
            margin = mine - theirs
            if board.winner == me:
                return 100000 + margin
            elif board.winner == "draw":
                return 0
            else:
                return -100000 + margin
        # Dynamic weights
        weights = self._get_weights(board)
        # Count discs
        black, white = board.score()
        mine = black if me == 1 else white
        theirs = white if me == 1 else black
        disc_diff = mine - theirs
        # Corner ownership
        corners = [
            (0, 0), (0, 7),
            (7, 0), (7, 7)
        ]
        corner_diff = sum(
            board.grid[r][c] == me for r, c in corners
        ) - sum(
            board.grid[r][c] == opp for r, c in corners
        )
        # Mobility
        mobility_diff = (
            len(board.legal_moves(me))
            - len(board.legal_moves(opp))
        )
        # Frontier discs
        frontier_diff = (
            self._frontier_count(board, opp)
            - self._frontier_count(board, me)
        )
        # Stable edge discs
        stable_diff = (
            self._stable_edge_count(board, me)
            - self._stable_edge_count(board, opp)
        )
        # Dangerous corner-adjacent squares
        danger_diff = (
            self._corner_risk(board, opp)
            - self._corner_risk(board, me)
        )
        # Final evaluation
        score = (
            weights["disc"] * disc_diff
            + weights["mobility"] * mobility_diff
            + weights["corner"] * corner_diff
            + weights["frontier"] * frontier_diff
            + weights["stable"] * stable_diff
            + danger_diff
        )
        return score

    
    
    def _count_empty(self, board):
        return sum(row.count(0)for row in board.grid)
    
    def _target_depth(self, board):
        empty = self._count_empty(board)
        if empty >= 45:
            return 4
        elif empty >= 35:
            return 5
        elif empty >= 25:
            return 6
        elif empty >= 17:
            return 7
        elif empty >= 11:
            return 9
        else:
            # Search the entire remaining game if time allows
            return empty
        
        
    def _check_deadline(self):
        if time.perf_counter() >= self.deadline:
            raise SearchTimeout()
        
    
    # def choose_move(self, board: Board, legal_moves: list):
    #     best_move = legal_moves[0]
    #     best_score = float("-inf")
    #     for move in legal_moves:
    #         new_board = board.copy()
    #         new_board.move(move)
    #         score = self._minimax(
    #             new_board,
    #             self.search_depth - 1
    #         )
    #         if score > best_score:
    #             best_score = score
    #             best_move = move
    #     return best_move
    
    
    
    # def choose_move(self, board: Board, legal_moves: list):
    #     legal_moves = self._ordered_moves(board, legal_moves)
    #     best_move = legal_moves[0]
    #     best_score = float("-inf")
    #     alpha = float("-inf")
    #     beta = float("inf")
    #     for move in legal_moves:
    #         new_board = board.copy()
    #         new_board.move(move)
    #         score = self._alphabeta(new_board,self.search_depth - 1,alpha,beta)
    #         if score > best_score:
    #             best_score = score
    #             best_move = move
    #         alpha = max(alpha, best_score)
    #     return best_move
    
    
    def choose_move(self, board: Board, legal_moves: list):
        if not legal_moves:
            return None
        best_move = legal_moves[0]
        target_depth = self._target_depth(board)
        self.deadline = (time.perf_counter() + self.time_budget)
        self.nodes_visited = 0
        self.last_completed_depth = 0
        # Iterative deepening
        for depth in range(1, target_depth + 1):
            iteration_move = best_move
            iteration_score = float("-inf")
            alpha = float("-inf")
            beta = float("inf")
            try:
                ordered_moves = self._ordered_moves(board, legal_moves)
                for move in ordered_moves:
                    self._check_deadline()
                    new_board = board.copy()
                    new_board.move(move)
                    score = self._alphabeta(new_board,depth - 1,alpha,beta)
                    if score > iteration_score:
                        iteration_score = score
                        iteration_move = move
                    alpha = max(alpha, iteration_score)
            except SearchTimeout:
                # Do not use a partially completed iteration
                break
            # Only save completed iterations
            best_move = iteration_move
            self.last_completed_depth = depth
        return best_move
    
    
    def _minimax(self, board: Board, depth: int):
        if depth == 0 or board.game_over():
            return self._evaluate(board)
            #return self.advanced_evaluate(board , self.player_id)
            #return board.evaluate(self.player_id)
        legal_moves = board.legal_moves()
        if not legal_moves:
            return self._evaluate(board)
            # return self.advanced_evaluate(board , self.player_id)
            #return board.evaluate(self.player_id)
        if board.turn == self.player_id:
            best_score = float("-inf")
            for move in legal_moves:
                new_board = board.copy()
                new_board.move(move)
                score = self._minimax(
                    new_board,
                    depth - 1
                )
                best_score = max(best_score, score)
            return best_score
        else:
            best_score = float("inf")
            for move in legal_moves:
                new_board = board.copy()
                new_board.move(move)
                score = self._minimax(
                    new_board,
                    depth - 1
                )
                best_score = min(best_score, score)
            return best_score
        
    
    def _alphabeta(self, board: Board, depth: int, alpha: float, beta: float):
        self._check_deadline()
        self.nodes_visited += 1
        if depth == 0 or board.game_over():
            return self._evaluate(board)
            # return self.advanced_evaluate(board , self.player_id)
            #return board.evaluate(self.player_id)
        
        legal_moves = self._ordered_moves(board,board.legal_moves())
        if not legal_moves:
            return self._evaluate(board)
            # return self.advanced_evaluate(board , self.player_id)
            #return board.evaluate(self.player_id)
        if board.turn == self.player_id:
            best_score = float("-inf")
            for move in legal_moves:
                new_board = board.copy()
                new_board.move(move)
                score = self._alphabeta(new_board,depth - 1,alpha,beta)
                best_score = max(best_score, score)
                alpha = max(alpha, best_score)
                if alpha >= beta:
                    break
            return best_score
        else:
            best_score = float("inf")
            for move in legal_moves:
                new_board = board.copy()
                new_board.move(move)
                score = self._alphabeta(new_board,depth - 1,alpha,beta)
                best_score = min(best_score, score)
                beta = min(beta, best_score)
                if alpha >= beta:
                    break
            return best_score
        
        
    
    # def _move_priority(self, board: Board, move: tuple):
    #     r, c = move
    #     # The four corners
    #     corners = {
    #         (0, 0),
    #         (0, 7),
    #         (7, 0),
    #         (7, 7)
    #     }
        
    #     # Always prioritize corners
    #     if move in corners:
    #         return 100
    #     # Squares adjacent to corners
    #     adjacent_to_corner = {
    #         # Top-left
    #         (0, 1): (0, 0),
    #         (1, 0): (0, 0),
    #         (1, 1): (0, 0),
            
    #         # Top-right
    #         (0, 6): (0, 7),
    #         (1, 7): (0, 7),
    #         (1, 6): (0, 7),
            
    #         # Bottom-left
    #         (7, 1): (7, 0),
    #         (6, 0): (7, 0),
    #         (6, 1): (7, 0),
            
    #         # Bottom-right
    #         (7, 6): (7, 7),
    #         (6, 7): (7, 7),
    #         (6, 6): (7, 7)
    #     }
    #     corner = adjacent_to_corner.get(move)
    #     # Avoid squares next to empty corners
    #     if corner is not None:
    #         cr, cc = corner
    #         if board.grid[cr][cc] == 0:
    #             return -200
    #     return 0
    
    # def _ordered_moves(self, board: Board, legal_moves: list):
    #     return sorted(
    #         legal_moves,
    #         key=lambda move: self._move_priority(board, move),
    #         reverse=True)
        
        
    def _ordered_moves(self, board, legal_moves, preferred=None):
        return sorted(
            legal_moves,
            key=lambda move: self._move_priority(
                board, move, preferred
            ),
            reverse=True
        )
        
        
        
    def _move_priority(self, board, move, preferred=None):
        r, c = move
        # Best move from the previous completed iteration
        if move == preferred:
            return 10000
        # Corners
        if move in self.corners:
            return 100
        # Dangerous squares near empty corners
        adjacent = {
            (0, 1): (0, 0), (1, 0): (0, 0),
            (1, 1): (0, 0),
            
            (0, 6): (0, 7), (1, 7): (0, 7),
            (1, 6): (0, 7),
            
            (7, 1): (7, 0), (6, 0): (7, 0),
            (6, 1): (7, 0),
            
            (7, 6): (7, 7), (6, 7): (7, 7),
            (6, 6): (7, 7)
        }
        corner = adjacent.get(move)
        if corner is not None:
            cr, cc = corner
            if board.grid[cr][cc] == 0:
                return -200
        # Edges
        if r in (0, 7) or c in (0, 7):
            return 20
        return 0
        
        
    def count_stable_discs(self, board: Board, player: int) -> int:
        stable = 0
        for r, c in self.corners:
            if board.grid[r][c] == player:
                stable += 1
        for c in range(self.SIZE):
            if board.grid[0][c] == player:
                stable += 0.3
            if board.grid[7][c] == player:
                stable += 0.3
        
        for r in range(self.SIZE):
            if board.grid[r][0] == player:
                stable += 0.3
            if board.grid[r][7] == player:
                stable += 0.3
        
        return int(stable)
    
    def _get_weights(self, board):
        empty = self._count_empty(board)
        phase = (60 - empty) / 60
        phase = max(0.0, min(1.0, phase))
        weights = {
            "disc": 0.5 + 7.5 * phase,
            "mobility": 10 - 8.5 * phase,
            "corner": 300,
            "frontier": 6 - 5 * phase,
            "stable": 12,}
        return weights
    
    
    def _stable_edge_count(self, board, player):
        stable = set()
        corners = [
            (0, 0, [(0, 1), (1, 0)]),
            (0, 7, [(0, -1), (1, 0)]),
            (7, 0, [(0, 1), (-1, 0)]),
            (7, 7, [(0, -1), (-1, 0)])
        ]
        for cr, cc, directions in corners:
            # Only count edges anchored by our own corner
            if board.grid[cr][cc] != player:
                continue
            for dr, dc in directions:
                r, c = cr, cc
                while (0 <= r < 8 and 0 <= c < 8 and board.grid[r][c] == player):
                    # Corners are already counted separately
                    if (r, c) not in {
                        (0, 0), (0, 7),
                        (7, 0), (7, 7)
                    }:
                        stable.add((r, c))
                    r += dr
                    c += dc
        return len(stable)
        
    
    
    
    def _frontier_count(self, board, player):
        count = 0
        for r in range(8):
            for c in range(8):
                if board.grid[r][c] != player:
                    continue
                is_frontier = False
                for dr in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        if dr == 0 and dc == 0:
                            continue
                        nr = r + dr
                        nc = c + dc
                        if 0 <= nr < 8 and 0 <= nc < 8:
                            if board.grid[nr][nc] == 0:
                                is_frontier = True
                                break
                    if is_frontier:
                        break
                if is_frontier:
                    count += 1
        return count
    
    
    def _corner_risk(self, board, player):
        risk = 0
        for corner, adjacent in CORNER_RISK.items():
            cr, cc = corner
            # Only dangerous if the corner is empty
            if board.grid[cr][cc] != 0:
                continue
            for (r, c), penalty in adjacent:
                if board.grid[r][c] == player:
                    risk += penalty
        return risk
    
    
    
    



