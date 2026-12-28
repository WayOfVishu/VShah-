// WEEK 1: Unit converter
//
// Goal: the user picks a conversion, types a value, and sees the result.
// Practises: functions, header files, constexpr, if statements, debugging.
//
// Suggested order: temperature.cpp, distance.cpp, io.cpp, then main().
//
// Debugger task: set a breakpoint in celsiusToFahrenheit, run, and look at the
// call stack and the value of the parameter.
//
// Stretch goals:
//   - Add kilograms <-> pounds in new weight.h and weight.cpp files.
//   - Reject temperatures below absolute zero (-273.15 C).

#include "distance.h"
#include "io.h"
#include "temperature.h"

#include <iostream>

int main()
{
    printMenu();
    const int choice{ getChoice() };

    // TODO: if choice is not 1-4, print a message and end the program.

    // TODO: call getValue(), run the matching conversion using if / else if,
    //       and pass the answer to printResult().

    std::cout << "You chose option " << choice << ". Conversion not written yet.\n";

    return 0;
}
