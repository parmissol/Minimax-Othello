
from base_ai import BaseAI
from board import Board

class StudentAI(BaseAI):

    def __init__(self, player_id: int):
        super().__init__(player_id)
        self.name = "black"
        self.search_depth = 4
        
    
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
    
    
    
    def choose_move(self, board: Board, legal_moves: list):
        best_move = legal_moves[0]
        best_score = float("-inf")
        alpha = float("-inf")
        beta = float("inf")
        for move in legal_moves:
            new_board = board.copy()
            new_board.move(move)
            score = self._alphabeta(new_board,self.search_depth - 1,alpha,beta)
            if score > best_score:
                best_score = score
                best_move = move
            alpha = max(alpha, best_score)
        return best_move
    
    
    
    def _minimax(self, board: Board, depth: int):
        if depth == 0 or board.game_over():
            return board.evaluate(self.player_id)
        legal_moves = board.legal_moves()
        if not legal_moves:
            return board.evaluate(self.player_id)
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
        if depth == 0 or board.game_over():
            return board.evaluate(self.player_id)
        legal_moves = board.legal_moves()
        if not legal_moves:
            return board.evaluate(self.player_id)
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
