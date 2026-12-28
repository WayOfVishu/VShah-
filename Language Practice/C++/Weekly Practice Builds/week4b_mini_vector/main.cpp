// WEEK 4b: Your own mini vector
//
// Goal: a growing array of ints that manages its own memory. This is the most
// valuable build in the plan, so take your time and draw the memory on paper.
//
// PART 1 (Sat Jan 23): everything except the move functions.
//   Suggested order: destructor, pushBack, getters, operator[], copy
//   constructor, copy assignment.
// PART 2 (Mon Jan 25, after chapter 22): set testMoves to true, then declare
//   and write the move constructor and move assignment.
//
// Passing every check doesn't prove your memory handling is right. With GCC or
// Clang on Linux or macOS, this catches leaks and double deletes on many setups:
//   g++ -std=c++20 -g -fsanitize=address *.cpp -o app
// Recent Visual Studio versions also offer AddressSanitizer in the project
// settings, but it doesn't report leaks there.
//
// Stretch goals:
//   - After chapter 26, turn it into a template: MiniVector<T>.
//   - Rewrite it from an empty file two weeks from now.

#include "check.h"
#include "mini_vector.h"

#include <utility> // for std::move

constexpr bool testMoves{ false }; // PART 2: change to true

int main()
{
    MiniVector numbers{};
    check(numbers.getSize() == 0, "starts empty");

    for (int i{ 0 }; i < 100; ++i)
        numbers.pushBack(i * 10);

    check(numbers.getSize() == 100, "holds 100 values");
    check(numbers.getCapacity() >= 100, "capacity grew to fit them");
    check(numbers[0] == 0 && numbers[50] == 500 && numbers[99] == 990, "values survive growing");

    numbers[0] = 7;
    check(numbers[0] == 7 && numbers[1] == 10, "operator[] can change one value");

    MiniVector copy{ numbers };
    check(copy.getSize() == 100 && copy[99] == 990, "copy has the same values");
    copy[0] = 1;
    check(copy[0] == 1 && numbers[0] == 7, "changing the copy leaves the original alone");

    MiniVector assigned{};
    assigned.pushBack(5);
    assigned = numbers;
    check(assigned.getSize() == 100 && assigned[99] == 990, "copy assignment copies values");
    assigned[0] = 2;
    check(assigned[0] == 2 && numbers[0] == 7, "assigned copy is independent");

    MiniVector& self{ numbers };
    numbers = self;
    check(numbers.getSize() == 100 && numbers[99] == 990, "self-assignment is safe");

    if constexpr (testMoves)
    {
        MiniVector moved{ std::move(numbers) };
        check(moved.getSize() == 100 && moved[99] == 990, "move constructor takes the values");
        check(numbers.getSize() == 0, "moved-from object is left empty");

        MiniVector target{};
        target.pushBack(1);
        target = std::move(moved);
        check(target.getSize() == 100 && target[99] == 990, "move assignment takes the values");
        check(moved.getSize() == 0, "moved-from object is left empty again");

        moved.pushBack(3);
        check(moved.getSize() == 1 && moved[0] == 3, "moved-from object can be reused");
    }

    return 0;
}
