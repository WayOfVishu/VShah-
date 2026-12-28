#include "board_checks.h"

#include "board.h"

#include <iostream>
#include <string_view>

// Written for you. Read it if a check fails and you don't see why.

namespace
{
    void check(bool passed, std::string_view description)
    {
        std::cout << (passed ? "PASS  " : "FAIL  ") << description << '\n';
    }
}

void runBoardChecks()
{
    constexpr Mark e{ Mark::empty };
    constexpr Mark x{ Mark::x };
    constexpr Mark o{ Mark::o };

    Board board{};
    check(placeMark(board, 4, x) && board[4] == x, "a mark can be placed");
    check(!placeMark(board, 4, o) && board[4] == x, "a taken square is refused");
    check(!placeMark(board, 9, o) && !placeMark(board, -1, o), "squares off the board are refused");

    check(findWinner(Board{}) == e, "an empty board has no winner");
    check(findWinner(Board{ x, x, x, o, o, e, e, e, e }) == x, "top row wins");
    check(findWinner(Board{ e, x, o, x, x, o, e, e, o }) == o, "right column wins");
    check(findWinner(Board{ x, o, e, o, x, e, e, e, x }) == x, "diagonal wins");
    check(findWinner(Board{ x, x, o, x, o, e, o, e, e }) == o, "other diagonal wins");

    constexpr Board draw{ x, o, x, x, o, o, o, x, x };
    check(findWinner(draw) == e, "a draw has no winner");
    check(isFull(draw), "a full board is full");
    check(!isFull(board), "a board with gaps is not full");
}
