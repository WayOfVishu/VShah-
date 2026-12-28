# LearnCpp: Modern C++
## Chapter 8 — Control Flow
**Source:** [learncpp.com, Chapter 8](https://www.learncpp.com/#Chapter8), lessons 8.1 to 8.15 and the chapter quiz
**In the plan:** Tuesday, January 5, Week 2. Lesson 8.7 is marked *skim* ([Learning Plan](../Learning%20Plan.md))

---

**Until now, your programs ran top to bottom.** With this chapter they can choose and repeat, which is what makes them able to do real work. It's the longest chapter of the basics, and the one with the most to practice.

| § | Topic | Lessons |
|---|---|---|
| **§1–§4** | **Choosing**: `if` in full, `if constexpr` | 8.1–8.4 |
| **§5–§6** | **`switch`** | 8.5–8.6 |
| **§7** | `goto` (skim) | 8.7 |
| **§8–§11** | **Repeating**: `while`, `do while`, `for`, `break`, `continue` | 8.8–8.11 |
| **§12** | Ending the program early | 8.12 |
| **§13–§15** | **Random numbers** | 8.13–8.15 |

**Which one do I use?**

| Situation | Use |
|---|---|
| Two or more unrelated conditions | `if` / `else if` / `else` |
| One integer, `char` or `enum` against fixed values | `switch` |
| Repeat a known number of times, or count | `for` |
| Repeat until something happens | `while` |
| The body must run at least once | `do while`, or `while (true)` with a `break` |

**The Week 2 build uses most of this**: a loop per guess, a loop per round, input checking, and random numbers.

**About this guide.** Written in its own words with its own examples. Programs were compiled with g++ 13.2 (`-std=c++20 -Wall -Wextra`), and the outputs shown are real. Points beyond the lessons are marked *(context)*.

---

## 1. Control Flow (lesson 8.1)

The **execution path** is the order in which statements run. A **straight-line program** always takes the same one. A **control flow statement** changes it, and jumping somewhere other than the next statement is called **branching**.

| Category | Statements |
|---|---|
| **Conditional** | `if`, `else`, `switch` |
| **Jumps** | `goto`, `break`, `continue` |
| **Function calls** | `f()`, `return` |
| **Loops** | `while`, `do while`, `for`, range-based `for` (Chapter 16) |
| **Halts** | `std::exit()`, `std::abort()` |
| **Exceptions** | `try`, `throw`, `catch` (Chapter 27) |

---

## 2. `if` Statements and Blocks (lesson 8.2)

**An `if` controls one statement, or one block.** Chapter 4 §10 has the basics.

**Always using braces is recommended**, especially while learning. It prevents three bugs:

1. Adding a second line that isn't really part of the `if`.
2. Commenting out the only line, which makes the *next* statement conditional.
3. The dangling `else` (§3.1).

```cpp
void check(int age)
{
    if (age >= 18)
    {
        std::cout << "adult\n";
    }
    else
    {
        std::cout << "minor\n";
    }
}
```

**`else if` or a second `if`?**

- **`if` … `else if`**: at most **one** branch runs. Use it when only the first match should count.
- **`if` … `if`**: **every** true one runs. Use it when the conditions are independent.

When every branch returns, `else` adds nothing, and a series of `if`s is cleaner.

---

## 3. Common `if` Problems (lesson 8.3)

### 3.1 Dangling `else`

An `else` belongs to the **nearest unmatched `if` in the same block**, whatever the indentation says:

```cpp
// warns: suggest explicit braces to avoid ambiguous 'else'
#include <iostream>

int main()
{
    int x { 15 };
    if (x >= 0)
        if (x <= 10)
            std::cout << "0 to 10\n";
    else                                  // really belongs to "if (x <= 10)"
        std::cout << "negative\n";
    return 0;
}
```

```text
negative
```

Braces fix it.

### 3.2 Null statements

A lone `;` is a **null statement**. By accident, it disconnects the `if` from its body:

```cpp
// warns: empty body in an if statement
#include <iostream>

int main()
{
    bool armed { false };
    if (armed);                           // the if ends here
        std::cout << "Boom\n";            // always runs
    return 0;
}
```

```text
Boom
```

### 3.3 Flatten nested `if`s

Deep nesting is hard to read. Two cures are combining conditions (`if (a && b)`) and **early returns**:

```cpp
#include <iostream>

void ride(int height, bool hasTicket)
{
    if (!hasTicket)                       // deal with the problems first
    {
        std::cout << "No ticket\n";
        return;
    }
    if (height < 140)
    {
        std::cout << "Too short\n";
        return;
    }
    std::cout << "Enjoy the ride\n";      // the normal case, not indented
}

int main()
{
    ride(150, true);
    ride(150, false);
    return 0;
}
```

```text
Enjoy the ride
No ticket
```

### 3.4 `=` for `==`

`if (x = 0)` assigns 0 and is then false. Warnings catch it.

---

## 4. `if constexpr` (lesson 8.4)

When the condition is a constant expression, C++17's `if constexpr` decides **at compile-time**, and only the chosen branch is kept:

```cpp
#include <iostream>

int main()
{
    constexpr double gravity { 9.8 };

    if constexpr (gravity == 9.8)
        std::cout << "Earth\n";
    else
        std::cout << "Elsewhere\n";
    return 0;
}
```

```text
Earth
```

An ordinary `if` works here too, and most compilers optimize it to the same thing. Prefer `if constexpr` when the condition is constant. It matters more with templates.

---

## 5. `switch` (lesson 8.5)

### 5.1 The form

```cpp
#include <iostream>

void printDigit(int x)
{
    switch (x)
    {
    case 1:
        std::cout << "One\n";
        break;
    case 2:
        std::cout << "Two\n";
        break;
    default:
        std::cout << "Something else\n";
        break;
    }
}

int main()
{
    printDigit(2);
    printDigit(9);
    return 0;
}
```

```text
Two
Something else
```

- The value is worked out **once**, and execution jumps to the matching `case`.
- **No match:** it jumps to `default`, or skips the whole `switch` if there isn't one.
- **`break`** leaves the `switch`. `return` leaves the function.
- `default` goes last. By convention labels aren't indented.

### 5.2 The restrictions

- The value must be an **integral type or an enum**. **No `std::string`, no `double`.**
- Every `case` must be a **constant expression**, and no two can be the same.
- It only tests **equality**. For ranges, use `if`.

### 5.3 `switch` or `if`?

Use `switch` to compare one value against a small set of fixed values. It shows that a single thing is being tested, it's evaluated once, and compilers can warn about missing enum cases ([Chapter 13](../Chapter%2013/Chapter%2013%20-%20Enums%20and%20Structs%20-%20Study%20Guide.md)).

---

## 6. Fallthrough and Scope in a `switch` (lesson 8.6)

### 6.1 Fallthrough

⚠️ **Without a `break`, execution carries on into the next case.** The next label doesn't stop it.

```cpp
// warns: this statement may fall through
#include <iostream>

int main()
{
    switch (2)
    {
    case 1: std::cout << "1 ";
    case 2: std::cout << "2 ";
    case 3: std::cout << "3 ";
    default: std::cout << "default ";
    }
    std::cout << '\n';
    return 0;
}
```

```text
2 3 default 
```

On the rare occasion you want it, say so with **`[[fallthrough]];`** as the last statement of the case.

### 6.2 Stacking labels is fine

Several labels in a row aren't fallthrough, because there's no statement between them:

```cpp
bool isVowel(char c)
{
    switch (c)
    {
    case 'a': case 'e': case 'i': case 'o': case 'u':
    case 'A': case 'E': case 'I': case 'O': case 'U':
        return true;
    default:
        return false;
    }
}
```

### 6.3 Variables in a case

**All the cases share one scope.** You can't initialize a variable in a case if a later case could jump past it:

```cpp
// does not compile: jump to case label crosses initialization
void f(int x)
{
    switch (x)
    {
    case 1:
        int y { 5 };
        std::cout << y;
        break;
    case 2:
        break;
    }
}
```

**Put the case's contents in a block:** `case 1: { int y { 5 }; ... break; }`.

---

## 7. `goto` (lesson 8.7, skim)

Jumps to a label elsewhere in the same function. **Avoid it.** It leads to "spaghetti code", where the path is impossible to follow, and a loop or a function nearly always does the job better. You may see it used to leave several nested loops at once.

---

## 8. `while` (lesson 8.8)

### 8.1 The form

```cpp
#include <iostream>

int main()
{
    int count { 1 };                  // 1. set up
    while (count <= 5)                // 2. test, before every iteration
    {
        std::cout << count << ' ';
        ++count;                      // 3. move toward the end
    }
    std::cout << "done\n";
    return 0;
}
```

```text
1 2 3 4 5 done
```

Each pass is an **iteration**. If the condition is false at the start, the body never runs.

### 8.2 Infinite loops

If the condition never becomes false, the loop never ends. Common causes: forgetting `++count`, or a stray semicolon: `while (count < 10);`.

**Sometimes you want one.** Write `while (true)` and leave with `break` or `return`. Stop a runaway program with **Ctrl+C**.

### 8.3 Loop variables

Short names (`i`, `j`, `k`) are fine. **Use signed integers.** This never ends:

```cpp
unsigned int count { 10 };
while (count >= 0)               // always true for an unsigned value
{
    std::cout << count << ' ';
    --count;                     // 0 wraps to 4294967295
}
```

### 8.4 Every Nth iteration

Use `%`. This prints a newline after every tenth number:

```cpp
#include <iostream>

int main()
{
    int count { 1 };
    while (count <= 20)
    {
        std::cout << count << ' ';
        if (count % 10 == 0)
            std::cout << '\n';
        ++count;
    }
    return 0;
}
```

```text
1 2 3 4 5 6 7 8 9 10 
11 12 13 14 15 16 17 18 19 20 
```

### 8.5 Nested loops

**The inner loop runs completely for every single pass of the outer one:**

```cpp
#include <iostream>

int main()
{
    int outer { 1 };
    while (outer <= 4)
    {
        int inner { 1 };              // created fresh for every row
        while (inner <= outer)
        {
            std::cout << inner << ' ';
            ++inner;
        }
        std::cout << '\n';
        ++outer;
    }
    return 0;
}
```

```text
1 
1 2 
1 2 3 
1 2 3 4 
```

`inner` is defined inside the outer loop so that it starts from 1 for each row.

---

## 9. `do while` (lesson 8.9)

The test comes **after** the body, so it always runs **at least once**. A menu is the usual example:

```cpp
// input: 9 0 2
#include <iostream>

int main()
{
    int choice {};                    // must be outside: the condition uses it
    do
    {
        std::cout << "Pick 1 or 2: ";
        std::cin >> choice;
    }
    while (choice != 1 && choice != 2);     // note the semicolon

    std::cout << "\nYou picked " << choice << '\n';
    return 0;
}
```

```text
Pick 1 or 2: Pick 1 or 2: Pick 1 or 2: 
You picked 2
```

⚠️ **The condition can't see variables defined inside the braces.**

**Prefer `while` when both would work.** The condition at the top is easier to find.

---

## 10. `for` (lesson 8.10)

### 10.1 The form

```
for (init; condition; end-expression)
    body
```

```cpp
#include <iostream>

int main()
{
    for (int i { 1 }; i <= 5; ++i)
        std::cout << i << ' ';
    std::cout << '\n';
    return 0;
}
```

```text
1 2 3 4 5 
```

**The order:** init (once), then condition → body → end-expression → condition → … The loop variable exists **only inside the loop**.

It's the same as §8.1's `while`, with all the bookkeeping in one place so you can't forget part of it.

### 10.2 Patterns

```cpp
#include <iostream>

int sumTo(int value)                          // accumulate
{
    int total { 0 };
    for (int i { 1 }; i <= value; ++i)
        total += i;
    return total;
}

int main()
{
    std::cout << sumTo(5) << '\n';

    for (int i { 9 }; i >= 0; i -= 3)         // count down, in steps
        std::cout << i << ' ';
    std::cout << '\n';

    for (int x { 0 }, y { 3 }; x < 4; ++x, --y)      // two counters
        std::cout << x << y << ' ';
    std::cout << '\n';

    for (char c { 'a' }; c <= 'c'; ++c)       // nested
    {
        std::cout << c;
        for (int i { 0 }; i < 3; ++i)
            std::cout << i;
        std::cout << '\n';
    }
    return 0;
}
```

```text
15
9 6 3 0 
03 12 21 30 
a012
b012
c012
```

### 10.3 Off-by-one errors

⚠️ **The most common loop bug: one pass too many or too few.** To run `n` times, use one of these and stick to it:

| Style | Values | Passes |
|---|---|---|
| `for (int i { 0 }; i < n; ++i)` | 0 to n−1 | n |
| `for (int i { 1 }; i <= n; ++i)` | 1 to n | n |

**Test with a very small `n`**: 0, 1 and 2 by hand.

**Use `<` or `<=`, not `!=`.** If the counter skips over the value, `!=` never stops.

### 10.4 Omitted parts

Any part can be empty. `for (;;)` loops forever, but `while (true)` says so more clearly.

### 10.5 `for` or `while`

- **There's an obvious loop variable: `for`.**
- **There isn't: `while`.**

**Define variables in the smallest scope**: if something is only needed inside the loop, define it inside.

---

## 11. `break` and `continue` (lesson 8.11)

| Statement | Effect |
|---|---|
| `break` | leaves the **innermost** loop or `switch` |
| `continue` | skips to the **next iteration** |
| `return` | leaves the whole function |

```cpp
// input: 5 -1 2 0
#include <iostream>

int main()
{
    int sum { 0 };
    while (true)
    {
        int num {};
        std::cin >> num;

        if (num == 0)
            break;                    // done: leave the loop
        if (num < 0)
            continue;                 // ignore negatives: next iteration

        sum += num;
    }
    std::cout << "Sum: " << sum << '\n';
    return 0;
}
```

```text
Sum: 7
```

⚠️ **`continue` in a `while` can skip your `++count`**, and then it loops forever. In a `for`, the end-expression still runs, so it's safe.

⚠️ **A `break` inside a `switch` inside a loop** leaves only the `switch`.

**Some people object to `break`, `continue` and early returns.** The lesson's advice: use them when they make the logic simpler, which is often.

---

## 12. Halts (lesson 8.12)

| Function | Kind of end | Cleans up local variables? |
|---|---|---|
| returning from `main` | normal | **yes** |
| `std::exit(code)` | normal, from anywhere | **no** |
| `std::abort()` | abnormal | no |

`std::exit` is in `<cstdlib>`, and it's what's called for you after `main` returns. `std::atexit(f)` registers a function to run on a normal exit.

**Return from `main` whenever you can.** Use a halt only when there's no safe way back. Exceptions (Chapter 27) are the better tool for serious errors.

---

## 13. Random Numbers: The Idea (lesson 8.13)

Computers do exactly what they're told, so real randomness is hard to come by. Programs use a **pseudo-random number generator** (PRNG): an algorithm whose output *looks* random.

1. It has **state**, set at the start by a **seed**.
2. Each call uses the state to make a number, and then updates the state.
3. **The same seed gives the same sequence, always.** It's **deterministic**.

That's useful (you can replay a bug) and a trap (forget to vary the seed, and every game is identical).

**A good PRNG** spreads its numbers evenly, is hard to predict from its earlier output, takes a long time to repeat (its **period**), and is fast. C++'s best built-in choice is the **Mersenne Twister**, `std::mt19937` in `<random>`. **Avoid `rand()`**, inherited from C: its quality is poor. **For security, use neither.** The Mersenne Twister's output can be predicted.

---

## 14. Using the Mersenne Twister (lesson 8.14)

### 14.1 The recipe

```cpp
#include <iostream>
#include <random>

int main()
{
    std::mt19937 mt { std::random_device{}() };       // engine, seeded once
    std::uniform_int_distribution<int> die { 1, 6 };  // 1 to 6, all equally likely

    for (int i { 0 }; i < 5; ++i)
        std::cout << die(mt) << ' ';                  // a new roll each time
    std::cout << '\n';
    return 0;
}
```

| Part | Job |
|---|---|
| `std::random_device{}()` | asks the operating system for an unpredictable number. The `{}` makes the object and the `()` calls it |
| `std::mt19937 mt { seed }` | the generator |
| `std::uniform_int_distribution<int> die { 1, 6 }` | turns raw output into a fair number **from 1 to 6, both included** |
| `die(mt)` | one roll |

**Why not `mt() % 6 + 1`?** The engine's range usually doesn't divide evenly, so some results would be slightly more likely. The distribution handles that.

### 14.2 Seed once

⚠️ **Never make a new engine for every number.** Reseeding each time ruins the quality, and seeding from the clock can give the same number over and over.

That's why the [Week 2 build's `randomInt`](../Weekly%20Practice%20Builds/week2_guessing_game/random_number.h) has a **`static`** engine: created and seeded on the first call, then reused ([Chapter 7 §11](../Chapter%207/Chapter%207%20-%20Scope,%20Duration,%20and%20Linkage%20-%20Study%20Guide.md)).

### 14.3 Debugging

**Use a fixed seed while testing**: `std::mt19937 mt { 5 };`. Every run is the same, so you can reproduce a bug. Put `random_device` back when you're done.

```cpp
#include <iostream>
#include <random>

int main()
{
    std::mt19937 a { 42 };
    std::mt19937 b { 42 };
    std::cout << std::boolalpha << (a() == b()) << '\n';     // same seed, same numbers
    return 0;
}
```

```text
true
```

### 14.4 Quick answers

- **Same sequence every run?** You didn't seed it, or you used a fixed seed.
- **Same number over and over?** You're creating the engine or reseeding inside the loop or function.
- **Is one `random_device` value enough to seed it?** `mt19937` has a very large state (624 numbers), so one 32-bit seed is **underseeding**. It's fine for games. The lesson shows `std::seed_seq` for a better job.

---

## 15. `Random.h` (lesson 8.15)

LearnCpp provides a header, `Random.h`, with a ready-made, well-seeded global generator: `#include "Random.h"`, then `Random::get(1, 6)`. It uses an **inline global variable** in a namespace, so every file shares one engine.

Your Week 2 folder has a smaller equivalent. Use one or the other in your own programs, and don't rewrite it each time.

---

## 16. Common Mistakes

| Mistake | Result | Fix |
|---|---|---|
| No `break` in a `case` | falls into the next one | `break` or `return` |
| `switch` on a `std::string` or `double` | compile error | `if` / `else if` |
| `case x:` with a non-constant `x` | compile error | a constant, or `if` |
| Forgetting `++i` in a `while` | infinite loop | update it, or use `for` |
| `for (...);` | empty body, and the block runs once | remove the `;` |
| `i <= n` starting from 0 | one pass too many | `i < n` |
| `i != 10` with `i += 3` | jumps past it | `i < 10` |
| Unsigned loop variable counting down | never negative, never stops | signed |
| `continue` before the update in a `while` | infinite loop | `for`, or update first |
| Variable for the `do while` condition defined inside | out of scope | define it before `do` |
| Creating the random engine inside the loop | poor or repeated values | create it once |
| `break` to leave two loops | leaves one | put the loops in a function and `return` |

---

## 17. Key Takeaways

- Put braces on every `if`, `else` and loop. They cost nothing.
- `else if` runs one branch. Separate `if`s run every true one.
- Handle the unusual cases first with an early return, and the main case stays unindented.
- `switch` works on integers, characters and enums, only for equality, and needs `break`.
- `while` tests first, `do while` tests last, `for` keeps the counter in one place.
- Check loops at their edges: 0, 1, and the last value.
- Signed loop variables, and `<` over `!=`.
- `break` leaves the loop, `continue` leaves the iteration, `return` leaves the function.
- A PRNG is deterministic: same seed, same sequence.
- `std::mt19937` for the engine, a **distribution** for the range, seeded **once** from `std::random_device`.

---

## 18. Glossary

| Term | Definition |
|---|---|
| **Branching** | Moving to a statement other than the next one |
| **`break`** | Leaves the enclosing loop or `switch` |
| **Case label** | `case value:`, a place a `switch` can jump to |
| **Conditional statement** | One that decides whether others run |
| **`continue`** | Skips the rest of this iteration |
| **Dangling else** | An `else` whose `if` isn't clear |
| **Deterministic** | Same input, same output |
| **Distribution** | Shapes a PRNG's output into the range and odds you want |
| **Execution path** | The sequence of statements run |
| **Fallthrough** | Running from one `case` into the next |
| **Halt** | A function that ends the program |
| **Infinite loop** | A loop whose condition never becomes false |
| **Iteration** | One pass through a loop |
| **Loop variable** | The variable that controls a loop |
| **Mersenne Twister** | The PRNG behind `std::mt19937` |
| **Null statement** | A lone `;` |
| **Off-by-one error** | One iteration too many or too few |
| **Period** | How long before a PRNG repeats |
| **PRNG** | Pseudo-random number generator |
| **Seed** | The value that sets a PRNG's starting state |
| **State** | Information kept between calls |

---

## 19. Questions to Test Your Understanding

1. How many times does each loop run? (a) `for (int i { 0 }; i < 10; ++i)` (b) `for (int i { 0 }; i <= 10; ++i)` (c) `for (int i { 5 }; i < 5; ++i)` (d) `for (int i { 10 }; i > 0; i -= 3)`

   <details>
   <summary>Answer</summary>

   (a) **10** (b) **11** (c) **0** (d) **4**: 10, 7, 4, 1

   </details>

2. What does this print?

   ```cpp
   #include <iostream>

   int main()
   {
       for (int i { 1 }; i <= 6; ++i)
       {
           if (i % 2 == 0)
               continue;
           if (i == 5)
               break;
           std::cout << i << ' ';
       }
       std::cout << "end\n";
       return 0;
   }
   ```

   <details>
   <summary>Answer</summary>

   **`1 3 end`**. 2 and 4 are skipped by `continue`. At 5, `break` ends the loop before printing.

   </details>

3. What does it print when `x` is 1? When `x` is 3?

   ```cpp
   int x { 1 };
   switch (x)
   {
   case 1:
       std::cout << "A";
       [[fallthrough]];
   case 2:
       std::cout << "B";
       break;
   default:
       std::cout << "C";
       break;
   }
   ```

   <details>
   <summary>Answer</summary>

   `x` is 1: **`AB`**, because case 1 falls into case 2. `x` is 3: **`C`**.

   </details>

4. What's wrong here? `for (unsigned int i { 9 }; i >= 0; --i) std::cout << i << ' ';`

   <details>
   <summary>Answer</summary>

   An unsigned value is **always >= 0**. After 0, `--i` wraps to 4,294,967,295, so it never ends. Use `int`.

   </details>

5. Convert to a `for` loop: `int n { 20 }; while (n > 0) { std::cout << n << ' '; n -= 5; }`. What does it print?

   <details>
   <summary>Answer</summary>

   ```cpp
   for (int n { 20 }; n > 0; n -= 5)
       std::cout << n << ' ';
   ```

   **`20 15 10 5`**. (0 isn't printed: the test is `n > 0`.)

   </details>

6. Explain the difference in output between `if`/`else if` and two separate `if`s, for `x = 15`:

   ```cpp
   int x { 15 };
   if (x > 5)
       std::cout << "over 5\n";
   else if (x > 10)
       std::cout << "over 10\n";
   ```

   <details>
   <summary>Answer</summary>

   As written, only `over 5` prints. The first true condition wins, and the second can **never** be reached. With two separate `if`s, both print. If you want the most specific message, test `x > 10` first.

   </details>

7. Write a loop that prints this, for `n` rows:

   ```
   5 4 3 2 1
   4 3 2 1
   3 2 1
   2 1
   1
   ```

   <details>
   <summary>Answer</summary>

   ```cpp
   int n { 5 };
   for (int outer { n }; outer >= 1; --outer)
   {
       for (int inner { outer }; inner >= 1; --inner)
           std::cout << inner << ' ';
       std::cout << '\n';
   }
   ```

   The outer loop counts the rows, and each row starts from the outer value.

   </details>

8. Your dice program prints `4 4 4 4 4`. Here's the function. What's wrong?

   ```cpp
   int roll()
   {
       std::mt19937 mt { 7 };
       std::uniform_int_distribution<int> die { 1, 6 };
       return die(mt);
   }
   ```

   <details>
   <summary>Answer</summary>

   A new engine is made on every call with the **same seed**, so each call gives the first number of the same sequence. Make the engine `static`, seeded from `std::random_device{}()`, so it's created once and moves forward with each call.

   </details>

9. When would you choose `do while` over `while`? Rewrite the menu example using `while (true)`.

   <details>
   <summary>Answer</summary>

   When the body has to run once before the test makes sense, such as asking before checking. The alternative:

   ```cpp
   int choice {};
   while (true)
   {
       std::cout << "Pick 1 or 2: ";
       std::cin >> choice;
       if (choice == 1 || choice == 2)
           break;
   }
   ```

   </details>

10. FizzBuzz: write `fizzbuzz(int count)`, printing 1 to `count`, with `fizz` for multiples of 3, `buzz` for multiples of 5 and `fizzbuzz` for both. Why does the order of the tests matter?

    <details>
    <summary>Answer</summary>

    ```cpp
    void fizzbuzz(int count)
    {
        for (int i { 1 }; i <= count; ++i)
        {
            if (i % 15 == 0)
                std::cout << "fizzbuzz\n";
            else if (i % 3 == 0)
                std::cout << "fizz\n";
            else if (i % 5 == 0)
                std::cout << "buzz\n";
            else
                std::cout << i << '\n';
        }
    }
    ```

    Test 15 first. Otherwise 15 matches `i % 3` and only prints `fizz`.

    </details>

11. You need to leave two nested loops as soon as a match is found. What's the cleanest way?

    <details>
    <summary>Answer</summary>

    Move the loops into a function and **`return`** when you find it. A `break` only leaves the inner loop. The alternative, a `bool found` tested in both conditions, works but is messier.

    </details>

---

## 20. Practice Ideas for Your Own Files

1. The falling ball from Chapter 4, with a loop: keep going, one second at a time, until it reaches the ground.
2. Print `a` to `z` with their ASCII codes, using a `char` loop variable.
3. `isPrime(int x)` for any positive `x`. Loop over possible divisors and return early. Then stop at `test * test <= x`, and work out why that's enough.
4. A `calculate(int, int, char)` with a `switch` on the operator.
5. FizzBuzz with "pop" for 7. Instead of listing every combination, test each divisor separately and remember whether you printed anything.
6. Roll two dice 1,000 times and count the sevens. It should be close to 167.

---

## 21. Where This Goes Next

- **[Chapter 7](../Chapter%207/Chapter%207%20-%20Scope,%20Duration,%20and%20Linkage%20-%20Study%20Guide.md)**: `static` locals and `inline`, which make a shared random generator work.
- **[Chapter 9](../Chapter%209/Chapter%209%20-%20Error%20Detection%20and%20Handling%20-%20Study%20Guide.md)**: loops that keep asking until the input is valid.
- **[Chapter 13](../Chapter%2013/Chapter%2013%20-%20Enums%20and%20Structs%20-%20Study%20Guide.md)**: enums, the best companion to `switch`.
- **Chapter 16** (Week 4): range-based `for`, the loop you'll use most on arrays.
- **[Week 2 build](../Weekly%20Practice%20Builds/week2_guessing_game/game.h)**: `playRound` is a `for` loop with a `break` or an early return in it.

---

*End of Chapter 8. Branches choose and loops repeat. Braces, early returns and small functions keep them readable. Most loop bugs are at the edges, so check the first and last pass. For randomness, seed one engine once and let a distribution pick the range.*
