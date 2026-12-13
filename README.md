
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




