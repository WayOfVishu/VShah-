#include "io.h"

#include <iostream>

void printMenu()
{
    std::cout << "1) Celsius to Fahrenheit\n";
    std::cout << "2) Fahrenheit to Celsius\n";
    std::cout << "3) Kilometres to miles\n";
    std::cout << "4) Miles to kilometres\n";
}

int getChoice()
{
    // TODO: prompt the user, read an int with std::cin, and return it.
    return 0;
}

double getValue()
{
    // TODO
    return 0.0;
}

void printResult(double value, std::string_view unit)
{
    // TODO
}
