#ifndef IO_H
#define IO_H

#include <string_view>

// Prints the four numbered options.
void printMenu();

// Asks for a menu option and returns what the user typed.
int getChoice();

// Asks for the number to convert and returns it.
double getValue();

// Prints a result such as:  Result: 212 F
void printResult(double value, std::string_view unit);

#endif
