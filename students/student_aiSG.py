import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)
sys.path.insert(0, os.path.dirname(current_dir))

from base_ai import BaseAI
from board import Board
import math


class StudentAI(BaseAI):
    def __init__(self, player_id: int):
        super().__init__(player_id)
        self.name = "ُSangDel"
        self.SIZE = 8
        self.P1 = 1
        self.P2 = 2

        self.corners = [(0, 0), (0, 7), (7, 0), (7, 7)]
        self.corner_adjacent = [(1, 0), (0, 1), (1, 1),
                               (1, 7), (0, 6), (1, 6),
                               (6, 0), (7, 1), (6, 1),
                               (6, 7), (7, 6), (6, 6)]

    def advanced_evaluate(self, board: Board, player : int) -> int:
        opp = self.P2 if player == self.P1 else self.P1

        if board.game_over():
            if board.winner == player:
                return 10000
            elif board.winner == opp:
                return -10000
            else:
                return 0

        mine = sum(row.count(player) for row in board.grid)
        theirs = sum(row.count(opp) for row in board.grid)
        total_discs = mine + theirs

        score = mine - theirs

        for r, c in self.corners:
            if board.grid[r][c] == player:
                score += 25
            elif board.grid[r][c] == opp:
                score -= 25

        for r, c in self.corner_adjacent:
            if board.grid[r][c] == player:
                score -= 15
            elif board.grid[r][c] == opp:
                score += 15
        player_moves = len(board.legal_moves(player))
        opp_moves = len(board.legal_moves(opp))
        if total_discs < 46:
            score += 2 * (player_moves - opp_moves)
        else:
            score -= 2 * (player_moves - opp_moves)
        return score



        # if total_discs < 46:
        #     score = mine - theirs

        #     for r, c in self.corners:
        #         if board.grid[r][c] == player:
        #             score += 25
        #         elif board.grid[r][c] == opp:
        #             score -= 25

        #     for r, c in self.corner_adjacent:
        #         if board.grid[r][c] == player:
        #             score -= 15
        #         elif board.grid[r][c] == opp:
        #             score += 15
        #     player_moves = len(board.legal_moves(player))
        #     opp_moves = len(board.legal_moves(opp))
        #     score += 2 * (player_moves - opp_moves)

        # else:
        #     score = mine - theirs

        #     for r, c in self.corners:
        #         if board.grid[r][c] == player:
        #             score += 25
        #         elif board.grid[r][c] == opp:
        #             score -= 25
        #     # stable_mine = self.count_stable_discs(board, player)
        #     # stable_opp = self.count_stable_discs(board, opp)
        #     # score += 10 * (stable_mine - stable_opp)

        #     player_moves = len(board.legal_moves(player))
        #     opp_moves = len(board.legal_moves(opp))
        #     score -= 1 * (player_moves - opp_moves)
        
        # return score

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



    def choose_move(self, board: Board, legal_moves: list):

        best_move = None
        best_reward = -math.inf
        legal_moves = self._ordered_moves(board, legal_moves)
        for move in legal_moves:
            new_board = board.copy()
            new_board.move(move)

            reward = self.minimax(new_board, self.depth(new_board))

            if reward > best_reward:
                best_reward = reward
                best_move = move

        return best_move

    def depth(self, board : Board):
        total_discs = sum(row.count(x) for row in board.grid for x in [1, 2])
    
        if total_discs <= 20:
            depth = 3
        # elif total_discs <= 45:
        #     depth = 4
        else:
            depth = 4 #5
        return depth

    def minimax(self, board, depth):


        if board.game_over() or depth == 0:
            return self.advanced_evaluate(board, self.player_id)
        
        current_legal = board.legal_moves()

        if not current_legal:
            return self.advanced_evaluate(board, self.player_id)

        if board.turn == self.player_id:
            op = "max"
            best_score = float("-inf")
        else:
            op = "min"
            best_score = float("inf")

        for move in current_legal:
            new_board = board.copy()
            new_board.move(move)
            score = self.minimax(new_board, depth-1)

            if op == "max":
                best_score = max(best_score, score)
            else:
                best_score = min(best_score, score)
        return best_score


    def alpha_beta(self, board, depth, alpha, beta):

        if board.game_over() or depth == 0:
            return self.advanced_evaluate(board, self.player_id)
        legal_moves = self._ordered_moves(board,board.legal_moves())
        current_legal = legal_moves

        if not current_legal:
            return self.advanced_evaluate(board, self.player_id)

        if board.turn == self.player_id:
            best_score = float("-inf")
            
            for move in current_legal:
                new_board = board.copy()
                new_board.move(move)
                score = self.alpha_beta(new_board, depth - 1, alpha, beta)

                best_score = max(best_score, score)

                alpha = max(alpha, best_score)
                if beta <= alpha:
                    break
            
            return best_score
        
        else:
            best_score = float("inf")
            
            for move in current_legal:
                new_board = board.copy()
                new_board.move(move)
                score = self.alpha_beta(new_board, depth - 1, alpha, beta)
                
                best_score = min(best_score, score)

                beta = min(beta, best_score)
                if beta <= alpha:
                    break
            
            return best_score
    
        
    def _move_priority(self, board: Board, move: tuple):
        r, c = move
        # The four corners
        corners = {
            (0, 0),
            (0, 7),
            (7, 0),
            (7, 7)
        }
        
        # Always prioritize corners
        if move in corners:
            return 100
        # Squares adjacent to corners
        adjacent_to_corner = {
            # Top-left
            (0, 1): (0, 0),
            (1, 0): (0, 0),
            (1, 1): (0, 0),
            
            # Top-right
            (0, 6): (0, 7),
            (1, 7): (0, 7),
            (1, 6): (0, 7),
            
            # Bottom-left
            (7, 1): (7, 0),
            (6, 0): (7, 0),
            (6, 1): (7, 0),
            
            # Bottom-right
            (7, 6): (7, 7),
            (6, 7): (7, 7),
            (6, 6): (7, 7)
        }
        corner = adjacent_to_corner.get(move)
        # Avoid squares next to empty corners
        if corner is not None:
            cr, cc = corner
            if board.grid[cr][cc] == 0:
                return -200
        return 0
    
    def _ordered_moves(self, board: Board, legal_moves: list):
        return sorted(
            legal_moves,
            key=lambda move: self._move_priority(board, move),
            reverse=True)
        