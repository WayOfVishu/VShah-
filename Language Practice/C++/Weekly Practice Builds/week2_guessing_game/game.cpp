#include "game.h"

#include "input.h"
#include "random_number.h"

#include <iostream>

void playRound(const GameSettings& settings, int& wins)
{
    const int secret{ randomInt(settings.min, settings.max) };

    // TODO: delete this line once the game works.
    std::cout << "(debug) the secret is " << secret << '\n';

    // TODO: give the player settings.maxGuesses tries.
    //   - Get each guess with getIntInRange().
    //   - Say "too high" or "too low", and how many tries are left.
    //   - On a win, congratulate them, update wins, and stop early.
    //   - On a loss, reveal the secret.
}
