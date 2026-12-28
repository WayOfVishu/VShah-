#ifndef GAME_H
#define GAME_H

// Structs are covered properly in chapter 13. For now: this groups three ints,
// and you read them with a dot, such as settings.min
struct GameSettings
{
    int min{ 1 };
    int max{ 100 };
    int maxGuesses{ 7 };
};

// Plays one full round. If the player wins, adds 1 to wins.
// Think about it: why is settings const& but wins a plain &?
void playRound(const GameSettings& settings, int& wins);

#endif
