# **Othello** implemantation with Minimax
## *Authors*
- Saba Najafian
- Saba Gorji
- Parmis Solgi

Course: Artificial Intelligence, Fall 2026, KNTU Instructor: Dr. Maryam Abdolali
## What is Othello ? 

### The Rules
>Black starts first. 
>Each player has a disc of their own and in each play they should place one disc.
>In each player's turn they should capture at least one of the opponents disc / pieces and change it to their own color. So, a move is legal if and only if it captures at least one of the opponent's pieces.
>The game finishes when the neither of the players don't have any moves left and the player with the most discs wins. 


>So, a move is legal if and only if
The destination square is empty.
There is at least one opponent's disc in a direction from that square.
That opponent's disc (or consecutive discs) is eventually bounded by one of your own discs.


### There are 8 possible actions 
>- Up
>- Down
>- Left
>- Right
>- upper left
>- upper right
>- lower left
>- lower right

---

## Project Explaination
In this project we are building a simple ai that is going to play the othello game. 
We have two players black and white and a single 8x8 board containing 64 squares.
Our ai agent is meant to connect to another program's agent and play against it. 
Eventually the agent must examine the board and make the best possible decision. 

We use the minmax because we want our agent to think ahead.

### Provided Base 

The heuristic evaluation function defined by the board would calculate a score for each player based on difference in the number of discs, owner of corners, and difference in the number of legal moves.

```
E(p) = D(p) + 25C(p) + 2M(p)
```

So, a move is legal if and only if
The destination square is empty.
There is at least one opponent's disc in a direction from that square.
That opponent's disc (or consecutive discs) is eventually bounded by one of your own discs.

---

# Solving the problem

## 1. Othello vs AI 

During the development process, our target was to challenge and defeat the competing/baseline AI implemented in `student_ai_G.py` (an agent codenamed **Gemini**). To achieve this, we developed our custom agent in `student_ai_SD.py` (codenamed **SangDel**), trying to improve its decision-making pipeline. 

While the benchmark AI (`student_ai_G.py`) relies on a standard heuristic evaluation and basic move ordering, our implementation (`student_ai_SD.py`) introduces a competitive edge through:
- **Phase-aware dynamic heuristic evaluation** (incorporating corner control, C/X square risk penalties, edge stability, frontier disc minimization, and actual mobility).
- **Time management with Iterative Deepening Search (IDS)** and graceful timeout interruptions via custom exceptions.
- **Enhanced Alpha-Beta Pruning** coupled with heuristic-driven move ordering to maximize cutoff efficiency and achieve deeper search depth within the tournament time limit.

---
## 2. Our focus points

### A. Corners
> First of all while it is important to get the corners fast it is also important to prevent the enemy from conquering them. Simply, giving more priority to the corners will make the algorithm lean towards them,but also may give the opponent the oppurtunity to get them faster. For example if we get the squares adjacent to the corner while the corner is empty, we are giving the chance to get the corner to the opponent in a silver plate. So we have to set a penalty to these adjacent squares while also giving a high priority to the corner itself. These adjacent squares are call frontiers meaning they give the opponent the chance to conquer our **empty** discs thus we are going to give them a small penalty too.

### B. Efficiency
> To make our alpha-beta more efficient, one way is to make the given legal moves, ordered. To do that, we are going to use the `_move_priority` method to give the legal moves a simple score first. This scoring system relies on the legal move position being in the corner or adjacent to it. If it is in the corner it is given a positive score and if it is adjacent to the corner it is given a negative score, if neither happens we simply give it the score `0`. After that, we sort them using these scores in the method `_ordered_moves` now instead of using the legal moves directly from the board, we are going to sort them first and then use them.

### C. Dynamic Evaluation
As we said earlier, it is of outmost important to get the corners. **Why ?** because they are permanent positions. There is noway to take the corner once they have been claimed. From now on we are going to call these positions the stable pieces and add their importance to our evaluation function. We are going to use the method `_stable_edge_count`, also there are other pieces that unlike the stable pieces can be claimed easily and can make oppurtuinity for the opponent to claim our pieces too. We are going to call them the frontiers and give them a penalty. We are going to use the method `_frontier_count`.

We are also trying to make our evaluation function dynamic so we have to consider the game flow and which phase of the game we are actually in each time that we are evaluating. Thus we are going to use the method `_get_weights` to count all the empty pieces first, then define the variable p such that: 
```
p = (60 - empty) / 60
```
 then force the p into the [0,1] interval, and define the weights of our evaluation based on which phase the game is in.

## 3. Code Structure (`student_ai_SD.py`)

Below is a detailed explanaition of the structure and functions implemented in `student_ai_SD.py`, ordered sequentially:

### A. Global Setup & Constants
- **`SearchTimeout(Exception)`**:  
  A custom exception class used to interrupt recursive tree searches cleanly whenever the time budget is exhausted, ensuring the agent always returns its best verified move before timing out.
- **`corners` & `CORNER_RISK`**:  
  Pre-computed board coordinates identifying the 4 board corners along with their hazardous adjacent squares (C-squares and X-squares). Each adjacent position is mapped to an empirically tuned penalty weight (e.g., `-50` for dangerous diagonal X-squares and `-25` for orthogonal C-squares) to prevent gifting corners to the opponent.

---

### B. Class: `StudentAI`

#### 1. `__init__(self, player_id: int)`
- **Role**: Constructor of the agent.
- **Details**: Initializes the agent’s identifier (`self.player_id`), agent name (`SangDel`), default search depth, statistics tracker (`self.nodes_visited`), and strict time constraints (`self.time_budget = 3.2` seconds). It also pre-configures corner reference sets to minimize runtime overhead.

#### 2. `_evaluate(self, board)`
- **Role**: Heuristic evaluation function calculating the relative strategic utility of a given board state.
- **Details**:
  - Handles terminal game states by granting large decisive scores (`+100,000` / `-100,000` adjusted by the winning margin).
  - Employs dynamic weighting determined by `_get_weights(board)` to adapt to different game phases (Early, Mid, Late game).
  - Computes a linear combination of strategic metrics:
    1. **Disc Difference**: Coin parity.
    2. **Corners**: Corner captures (highest value tiles).
    3. **Corner Risk**: Penalties for occupying squares adjacent to uncaptured corners.
    4. **Stable Edges**: Count of secure edge chains.
    5. **Frontier Discs**: Penalizes exposed pieces adjacent to empty spaces (which are prone to flips).
    6. **Mobility**: Ratio of current legal moves relative to the opponent's moves.

#### 3. `_count_empty(self, board)`
- **Role**: Board utility helper.
- **Details**: Counts the remaining empty squares (`EMPTY`) on the board to assess game phase progression.

#### 4. `_target_depth(self, board)`
- **Role**: Dynamic search depth selector.
- **Details**: Dynamically adjusts the target search depth according to the number of remaining empty tiles. As the branching factor drops in the late game (Endgame), it increases the search depth to find winning paths.

#### 5. `_check_deadline(self)`
- **Role**: Strict runtime monitoring.
- **Details**: Compares `time.time()` against `self.deadline`. If the search exceeds the allocated time limit, it immediately raises `SearchTimeout`, triggering a fallback to the best result found in the most recently completed iterative deepening iteration.

#### 6. `choose_move(self, board: Board, legal_moves: list)`
- **Role**: High-level move selection.
- **Details**:
  - Sets the absolute deadline using `self.time_budget`.
  - Implements **Iterative Deepening Search (IDS)**, starting from depth 1 and progressively increasing to `target_depth`.
  - Safely catches `SearchTimeout` to retain the best move computed by the last completed search, guaranteeing optimal execution within real-time constraints.

#### 7. `_minimax(self, board: Board, depth: int)`
- **Role**: Classical recursive Minimax implementation.
- **Details**: Serves as a baseline recursive search mechanism that evaluates all subtrees without pruning. It includes deadline validation (`_check_deadline()`) at each node expansion and alternates maximizing and minimizing layers depending on player turns.

#### 8. `_alphabeta(self, board: Board, depth: int, alpha: float, beta: float)`
- **Role**: Advanced branch-and-bound adversarial search engine with Alpha-Beta pruning.
- **Details**:
  - Tracks node expansions via `self.nodes_visited`.
  - Enforces time cutoff checks at every node expansion.
  - Generates successor states and orders moves strategically using `_ordered_moves(board, moves)` to maximize early cutoffs.
  - Dynamically updates $\alpha$ (for the maximizing player) and $\beta$ (for the minimizing player), pruning unpromising branches as soon as $\beta \le \alpha$.
  - Handles turns where only one player has legal moves, and terminates either when reaching leaf depth (`depth == 0`) or upon game over.

  #### 9. `_ordered_moves(self, board, legal_moves, preferred=None)`
  - **Role**: Ordering moves for furthur operation and search optimization.
  - **Details**:Sorts legal moves in descending order based on their heuristic priority computed by `_move_priority`. By prioritizing high-yield candidate moves first, it increases the number of early alpha-beta cutoffsr.

  #### 10. `_move_priority(self, board, move, preferred=None)`
  - **Role**: A scoring function for different legal moves.
  - **Details**:
  - **Preferred Move**: Receives the highest priority (`+10,000`) if it matches the best move identified in the previous Iterative Deepening iteration.
  - **Corners**: Awarded `+100` points due to their permanent stability.
  - **Dangerous Adjacent Squares (C/X-squares)**: Penalized heavily (`-200`) if the adjacent corner is currently unoccupied, discouraging accidental corner gifts.
  - **Edge Positions**: Granted `+20` points for positional stability.
  - **Interior / Other Squares**: Assigned a neutral baseline priority of `0`.

  #### 11. `count_stable_discs(self, board: Board, player: int)`
  - **Role**:Stablity evaluator.
  - **Details**:Scans the board starting from secured corners along adjacent row and column edges to compute the number of permanently stable discs (pieces that cannot be flipped for the remainder of the game).

  #### 12. `_get_weights(self, board)`
  - **Role**:Adaptive phase-based weight controller.
  - **Details**: Dynamically selects heuristic evaluation weights depending on the game phase, measured by the number of remaining empty squares:
  - **Early Game (> 40 empty squares)**: Prioritizes mobility and corner risk avoidance; disc count difference is downplayed to avoid early over-expansion.
  - **Mid Game (20 to 40 empty squares)**: Balances corner control, frontier exposure, and edge stability while maintaining healthy mobility.
  - **Late Game / Endgame (< 20 empty squares)**: Strongly shifts emphasis toward coin parity (raw disc count) and permanent stable edges to seal the victory.

  #### 13. `_stable_edge_count(self, board, player)`
  - **Role**:Stablity analyzer.
  - **Details**:Iterates through all four board borders (top, bottom, left, right). For each border anchored by an owned corner, it traces contiguous lines of the player's discs. Because an unbroken line of discs anchored to a corner cannot be outflanked, these are credited as guaranteed stable discs.

#### 14. `_frontier_count(self, board, player)`
  - **Role**:Finding oppurtunity and stable pieces.
  - **Details**:Counts the player's "frontier" discs—pieces that have at least one of their 8 neighboring squares empty. A high frontier count indicates an overexposed position that gives the opponent numerous flipping opportunities; minimizing this value keeps the player's formations compact and safe.

#### 15. `_corner_risk(self, board, player)`
  - **Role**:Specialized trap-avoidance penalty counter.
  - **Details**:Cross-references the board state with the `CORNER_RISK` table. Whenever the player occupies a vulnerable C-square or X-square adjacent to an empty corner,it steers the search tree away from tactical blunders.