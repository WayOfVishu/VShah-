#include "input.h"

#include <iostream>
#include <limits> // for std::numeric_limits, used when clearing bad input

// Lesson 9.5 is your guide for this whole file.

// TODO: write a small helper that throws away the rest of the current line.
//       Both functions below will need it.

int getIntInRange(std::string_view prompt, int min, int max)
{
    // TODO: loop until the input is valid.
    //   1. Print the prompt and read an int.
    //   2. If the read failed: recover std::cin, discard the line, try again.
    //      If the input has ended for good (std::cin.eof()), trying again would
    //      loop forever, so exit the program instead.
    //   3. If extra characters follow the number, reject it.
    //   4. If it is outside min to max, say so and try again.
    return min;
}

bool askPlayAgain()
{
    // TODO
    return false;
}
