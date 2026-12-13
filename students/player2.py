import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)
sys.path.insert(0, os.path.dirname(current_dir))

from student_ai import StudentAI
from board import Board
import math


class StudentAI(StudentAI):
    def __init__(self, player_id: int):
        super().__init__(player_id)
        self.name = "Player 2"

    def choose_move(self, board: Board, legal_moves: list):

        best_move = None
        best_reward = -math.inf

        for move in legal_moves:
            new_board = board.copy()
            new_board.move(move)

            reward = self.alpha_beta(new_board, super().depth(new_board), -math.inf, math.inf)

            if reward > best_reward:
                best_reward = reward
                best_move = move

        return best_move