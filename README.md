
// what is othello ? 

## the rules 
>black starts first 
>each player has a disc of their own and in each play they should place one disc 
>in each player 's turn they should capture at least one of the opponents disc / pieces and change it to their own color .so a move is legal if and only if it captures at least one of the opponent's pieces .
>the game finishes when the neither of the players don't have any moves left and the player with the most discs wins 


so a move is legal if and only if
The destination square is empty.
There is at least one opponent's disc in a direction from that square.
That opponent's disc (or consecutive discs) is eventually bounded by one of your own discs.


// there are 8 possible actions 
>Up
>Down
>Left
>Right
>upper left
>upper right
>lower left
>lower right

in this project we are building a simple ai that is going to play the othello game 
we have two players black and white and a single 8x8 board containing 64 squares .
our ai agent is meant to connect to another program's agent and play against it 
eventually the agent must examine the board and make the best possible decision 

we use the minmax because we want our agent to think ahead 

// provided base 

> the heuristic evaluation function defined by the board would calculate a score for each player based on difference in the number of discs , owner of corners , and Difference in the number of legal moves 

\[
E(p)=D(p)+25C(p)+2M(p)
\]

differences in number of discs  , difference of the ownership of the corners and at last difference of the number of legal moves 
so a move is legal if and only if
The destination square is empty.
There is at least one opponent's disc in a direction from that square.
That opponent's disc (or consecutive discs) is eventually bounded by one of your own discs.




















to improve our algorithm its strategy we have to focus on some ideas :
1. we have to make our algo lean towards the corners and try to conquer them .
2. creating a dynamic heuristic instead of the simple and constant weighted heuristic defined in the board 
3. make sure to set a deadline and manage depth efficiently while also trying to find the best solution in the given time 

these are the main three ideas that we used to create our strategy . 


## corners 
first of all while it is important to get the corners fast it is also important to prevent the enemy from conquering them .
simply giving more priority to the corners will make the algo lean towards them but also may give the opponent the oppurtunity to get them faster . for example if we get the squares adjacent to the corner while the corner is empty we are giving the chance to get the corner to the opp in a silver plate . so we have to set a penalty to these adjacent squares while also giving a high priority to the corner itself .
these adjacent squares are call frontiers meaning they give the opp the chance to conquer our / empty discs thus we are going to give them a small penalty too .




## efficiency 
to make our alpha beta more efficient one way is to make the given legal moves ordered to do that we are going to use the <_move_priority> method to give the legal moves a simple score first . this scoring system relies on the legal move position being in the corner or adjacent to it . if it is in the corner it is given a positive score and if it is adjacent to the corner it is given a negative score , if neither happens we simply give it the score 0 . after that we sort them using these scores in the method <_ordered_moves> now instead of using the legal moves directly from the board we are going to sort them first and then use them .

## dynamic evaluation function 
as we said earlier it is of outmost important to get the corners . why ? because they are permanent positions . there is noway to take the corner once they have been claimed . from now on we are going to call these positions the stable pieces and add their importance to our evaluation func . we are going to use the method <_stable_edge_count>
also there are other pieces that unlike  the stable pieces can be claimed easily and can make oppurtuinity for the opp to claim our pieces too . we are going to call them the frontiers and give them a penalty . we are going to use the method <_frontier_count>

we are also trying to make our evaluation function dynamic so we have to consider the game flow and which phase of the game we are actually in each time that we are evaluating . thus we are going to use the method <_get_weights> to count all the empty pieces first then define the variable p such that p = (60 -empty ) /60 then force the p into the [0,1] interval . and define the weights of our evaluation based on which phase the game is in  . 
