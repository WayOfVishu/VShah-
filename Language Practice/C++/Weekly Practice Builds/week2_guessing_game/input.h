#ifndef INPUT_H
#define INPUT_H

#include <string_view>

// Keeps asking until the user enters a whole number from min to max.
// Must handle: letters, extra characters after the number, numbers too big
// for an int, and numbers outside the range.
int getIntInRange(std::string_view prompt, int min, int max);

// Keeps asking until the user enters y or n. Returns true for y.
bool askPlayAgain();

#endif
