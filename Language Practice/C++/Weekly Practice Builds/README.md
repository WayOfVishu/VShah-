# C++ weekly builds

| Folder | When | Uses chapters |
|---|---|---|
| `week1_unit_converter` | Sat Jan 2 | 0-6 |
| `week2_guessing_game` | Sat Jan 9 | 7-11, F.1, 12.1-12.6 |
| `week3_bank_account` | Sat Jan 16 | 12.7-15 |
| `week4a_tic_tac_toe` | Sat Jan 23 | 16-18 |
| `week4b_mini_vector` | Start Sat Jan 23, add move support Mon Jan 25 | 19, 21, 22 |
| `week5_expense_tracker` | Sat Jan 30 - Sun Jan 31 | Everything |

## How to work

1. Read the header (`.h`) files first. They describe what each function must do.
2. Search for `TODO`. Each one is yours to write.
3. Do one TODO, compile, run, repeat. Don't write everything and then compile.
4. Weeks 3, 4a and 4b print PASS/FAIL checks. They start out mostly FAIL.
   A few may PASS by luck before you write anything.
5. Once it works, try the stretch goals at the top of `main.cpp`.

## Building

These projects need C++20.

**Visual Studio, Visual Studio Code or CLion:** open this whole folder as a
CMake project, then pick the week you want to run. VS Code needs its C++ and
CMake Tools extensions.

**Any IDE, by hand:** create an empty console project, add every `.cpp` and `.h`
file from ONE week's folder, and set the language standard to C++20.

**Command line**, from inside a week's folder:

    g++ -std=c++20 -Wall -Wextra *.cpp -o app

## Warnings you will see

"Unused parameter" warnings point at functions you haven't written yet. They
vanish as you fill in the TODOs. If you turned on "treat warnings as errors"
(lesson 0.11), turn it off until the TODOs are done, or the starter won't build.
