import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)
sys.path.insert(0, os.path.dirname(current_dir))

from students.student_ai_SD import StudentAI
from board import Board
import math


class StudentAI(StudentAI):
    def __init__(self, player_id: int):
        super().__init__(player_id)
        self.name = "Najafian"

    def choose_move(self, board: Board, legal_moves: list):
        return super().choose_move(board, legal_moves)
    