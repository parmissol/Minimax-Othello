import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)        # پوشه students
sys.path.insert(0, os.path.dirname(current_dir))  # پوشه code

from base_ai import BaseAI
from board import Board
import math


class StudentAI(BaseAI):
    def __init__(self, player_id: int):
        super().__init__(player_id)
        self.name = "ُSangDel"

    def choose_move(self, board: Board, legal_moves: list):

        best_move = None
        best_reward = -math.inf

        for move in legal_moves:
            new_board = board.copy()
            new_board.move(move)

            reward = self.minimax(new_board, 3)

            if reward > best_reward:
                best_reward = reward
                best_move = move

        return best_move

    def minimax(self, board, depth):

        if board.game_over() or depth == 0:
            return board.evaluate(self.player_id)
        
        current_legal = board.legal_moves()

        if not current_legal:
            return board.evaluate(self.player_id)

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
            return board.evaluate(self.player_id)

        current_legal = board.legal_moves()

        if not current_legal:
            return board.evaluate(self.player_id)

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