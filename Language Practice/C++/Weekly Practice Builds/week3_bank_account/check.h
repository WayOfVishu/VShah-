#ifndef CHECK_H
#define CHECK_H

#include <iostream>
#include <string_view>

// Prints PASS or FAIL. Written for you.
inline void check(bool passed, std::string_view description)
{
    std::cout << (passed ? "PASS  " : "FAIL  ") << description << '\n';
}

#endif
