#include "board.h"

#include <iostream>

void printBoard(const Board& board)
{
    // TODO
    std::cout << "(printBoard is not written yet)\n";
}

bool placeMark(Board& board, int index, Mark mark)
{
    // TODO
    return false;
}

Mark findWinner(const Board& board)
{
    // TODO: there are 8 winning lines. Instead of 8 if statements, store the
    //       lines in an array and loop over them.
    return Mark::empty;
}

bool isFull(const Board& board)
{
    // TODO: write it with a loop, then again with a standard algorithm
    //       (lesson 18.3).
    return false;
}
