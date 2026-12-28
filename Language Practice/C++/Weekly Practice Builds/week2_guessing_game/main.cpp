// WEEK 2: Guessing game that survives any bad input
//
// Goal: guess a secret number from 1 to 100 in 7 tries, with "too high" and
// "too low" hints. No input should be able to break it.
// Practises: loops, scope, std::cin errors, templates, references.
//
// Suggested order: largest.h, input.cpp, game.cpp, then the loop in main().
//
// Try to break it with:  abc    12abc    5.5    -3    999999999999    (just Enter)
//
// Stretch goals:
//   - Let the player choose the range and number of tries.
//   - Swap roles: the computer guesses your number. What strategy never fails?

#include "game.h"
#include "input.h"
#include "largest.h"

#include <iostream>

int main()
{
    // Quick test of your template. Expect: 7 2.5
    std::cout << largest(3, 7) << ' ' << largest(2.5, 1.5) << '\n';

    GameSettings settings{};
    int wins{ 0 };

    // TODO: keep playing rounds until askPlayAgain() returns false.
    playRound(settings, wins);

    std::cout << "Rounds won: " << wins << '\n';

    return 0;
}
