// WEEK 4a: Tic-tac-toe
//
// Goal: a two-player game in the terminal.
// Practises: std::array, enum class, loops over arrays, splitting logic
// from input and output.
//
// Suggested order: finish board.cpp until every check passes, then write the
// game loop below. Testing the rules first makes the game itself easy.
//
// Stretch goals:
//   - Add a computer player that picks a random empty square.
//   - Make it win when it can, and block you when it must.

#include "board.h"
#include "board_checks.h"

#include <iostream>

int main()
{
    runBoardChecks(); // TODO: remove this call once everything passes.

    Board board{};
    printBoard(board);

    // TODO: the game loop.
    //   1. X goes first.
    //   2. Ask the current player for a square from 1 to 9. Reuse your
    //      getIntInRange from week 2, and convert to an index from 0 to 8.
    //   3. If placeMark() returns false, ask again.
    //   4. Print the board. Stop if someone won or the board is full.
    //   5. Switch players.

    return 0;
}
