#ifndef RANDOM_NUMBER_H
#define RANDOM_NUMBER_H

#include <random>

// This one is written for you. Lessons 8.13-8.15 explain how it works.
// Think about it: what would go wrong if the engine were not static?
inline int randomInt(int min, int max)
{
    static std::mt19937 engine{ std::random_device{}() };
    std::uniform_int_distribution<int> range{ min, max };
    return range(engine);
}

#endif
