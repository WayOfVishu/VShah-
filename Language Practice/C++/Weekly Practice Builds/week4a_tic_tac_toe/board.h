#ifndef BOARD_H
#define BOARD_H

#include <array>

enum class Mark
{
    empty,
    x,
    o,
};

// Squares are numbered like this:
//   0 1 2
//   3 4 5
//   6 7 8
using Board = std::array<Mark, 9>;

// Prints the board. Show empty squares as their number from 1 to 9, so
// players know what to type.
void printBoard(const Board& board);

// Puts mark on the square and returns true. If the index is outside 0-8 or
// the square is taken, changes nothing and returns false.
bool placeMark(Board& board, int index, Mark mark);

// Returns the mark with three in a row, or Mark::empty if nobody has won.
Mark findWinner(const Board& board);

// Returns true if no square is empty.
bool isFull(const Board& board);

#endif
