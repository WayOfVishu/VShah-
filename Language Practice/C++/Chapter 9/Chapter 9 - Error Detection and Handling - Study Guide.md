# LearnCpp: Modern C++
## Chapter 9 — Error Detection and Handling
**Source:** [learncpp.com, Chapter 9](https://www.learncpp.com/#Chapter9), lessons 9.1 to 9.6 and the chapter quiz
**In the plan:** Wednesday, January 6, Week 2, together with [Chapter 10](../Chapter%2010/Chapter%2010%20-%20Type%20Conversion,%20Aliases,%20and%20Deduction%20-%20Study%20Guide.md) ([Learning Plan](../Learning%20Plan.md))

---

**Chapter 3 was about finding a bug you know you have. This one is about finding the ones you don't know about, and surviving everything a user can type.**

| § | Topic | Lessons |
|---|---|---|
| **§1–§2** | **Testing**: small tests, and how much is enough | 9.1–9.2 |
| **§3** | The common semantic errors, in one list | 9.3 |
| **§4** | **Handling errors** in functions | 9.4 |
| **§5** | **`std::cin` and bad input** | 9.5 |
| **§6** | **`assert` and `static_assert`** | 9.6 |

**The section you'll use this week is §5.** The [Week 2 guessing game](../Weekly%20Practice%20Builds/week2_guessing_game/input.h) counts as done when none of these can break it: `abc`, `12abc`, `5.5`, `-3`, `999999999999`, and just Enter.

**One distinction runs through the chapter:**

| | A mistake by the programmer | A problem from outside |
|---|---|---|
| **Example** | calling `divide(x, 0)` from your own code | the user typing `0` |
| **Should it ever happen?** | no: it's a bug | yes, expect it |
| **Tool** | `assert` | error handling (`if`, retry, return an error) |

**About this guide.** Written in its own words with its own examples. Programs were compiled with g++ 13.2 (`-std=c++20 -Wall -Wextra`), and the outputs shown are real. Points beyond the lessons are marked *(context)*.

---

## 1. Testing Your Code (lesson 9.1)

### 1.1 Why small tests

You can't try every possible input, even for two integers. So pick tests that tell you the most, and **test small pieces as you write them**. Testing one function by itself is **unit testing**. If `add` and `multiply` are each known to work, a wrong answer from the program that uses them has fewer places to hide.

**Scope creep**, adding features you didn't plan, is one way a finished program becomes an untested one.

### 1.2 Three stages of effort

**1. Informal:** write the function, try a few calls in `main`, delete them. Fine for tiny things.

**2. Preserved:** keep the calls in a test function, so you can run them again.

**3. Automated:** the test knows the right answers and speaks up only when something's wrong:

```cpp
#include <iostream>

bool isLowerVowel(char c)
{
    switch (c)
    {
    case 'a': case 'e': case 'i': case 'o': case 'u':
        return true;
    default:
        return false;
    }
}

// Returns the number of the first failed test, or 0 if all passed
int testIsLowerVowel()
{
    if (!isLowerVowel('a')) return 1;
    if (!isLowerVowel('u')) return 2;
    if (isLowerVowel('q'))  return 3;
    if (isLowerVowel('A'))  return 4;
    return 0;
}

int main()
{
    int result { testIsLowerVowel() };
    if (result != 0)
        std::cout << "Test " << result << " failed\n";
    else
        std::cout << "All tests passed\n";
    return 0;
}
```

```text
All tests passed
```

**The real gain comes later:** when you change the function, one run tells you whether you broke it. Your weekly builds use the same idea, with a `check(condition, "description")` that prints PASS or FAIL ([check.h](../Weekly%20Practice%20Builds/week3_bank_account/check.h)).

**Unit testing frameworks** (Catch2, GoogleTest, doctest) do this on a larger scale. **Integration testing** checks that the pieces work *together*.

---

## 2. Code Coverage (lesson 9.2)

**Coverage** is how much of the code your tests actually run.

| Kind | Asks | Goal |
|---|---|---|
| **Statement coverage** | Did every statement run? | a start |
| **Branch coverage** | Was every branch taken, both ways? | **aim for 100%** |
| **Loop coverage** | Was each loop run 0, 1 and 2 times? | the **0, 1, 2 test** |

**Statement coverage isn't enough:**

```cpp
int foo(int x, int y)
{
    int z { y };
    if (x > y)
    {
        z = x;
    }
    return z;
}
```

`foo(1, 0)` runs every statement. But the case where the `if` is false hasn't been tried. Add `foo(0, 1)` for full branch coverage. *(And `foo(1, 1)` is worth it: it's the boundary.)*

**0, 1, 2 for loops:** if a loop works 0, 1 and 2 times, it nearly always works for more.

**Pick inputs by category:**

| Type | Try |
|---|---|
| Integers | negative, 0, positive, the edges of any condition, very large |
| Floating point | the same, plus values that don't store exactly (0.1) and ones slightly either side of a boundary |
| Strings | empty, ordinary, with spaces (leading, trailing, only spaces), very long |

---

## 3. Common Semantic Errors (lesson 9.3)

A checklist for "it compiles and it's wrong". You've met them all:

| Error | Example | See |
|---|---|---|
| **Wrong condition** | `>=` where `>` was meant | |
| **Infinite loop** | the counter isn't updated, or is unsigned | [Ch. 8 §8](../Chapter%208/Chapter%208%20-%20Control%20Flow%20-%20Study%20Guide.md) |
| **Off by one** | `<=` instead of `<` | Ch. 8 §10.3 |
| **Precedence** | `!x > y` | [Ch. 6 §8.2](../Chapter%206/Chapter%206%20-%20Operators%20-%20Study%20Guide.md) |
| **Floating point precision** | `==` on calculated doubles | Ch. 6 §7 |
| **Integer division** | `5 / 3` is 1 | [Ch. 4 §4.4](../Chapter%204/Chapter%204%20-%20Fundamental%20Data%20Types%20-%20Study%20Guide.md) |
| **Accidental null statement** | `if (x);` | Ch. 8 §3.2 |
| **Missing braces** | the second statement always runs | Ch. 4 §10.2 |
| **`=` for `==`** | `if (x = 0)` | Ch. 4 §10.3 |
| **Missing `()`** | `if (isReady)` where `isReady` is a function: always true | [Ch. 2 §1.3](../Chapter%202/Chapter%202%20-%20Functions%20and%20Files%20-%20Study%20Guide.md) |

**Most of these produce a warning** with `-Wall -Wextra`. Read them.

---

## 4. Detecting and Handling Errors (lesson 9.4)

### 4.1 Happy path, sad path

The **happy path** is when everything goes right. Most new programmers test only that. **Sad paths** are where something fails. Most errors come from wrong **assumptions**:

- that a function you called succeeded
- that input is in the right form
- that a caller passed sensible arguments

### 4.2 Four strategies

| Strategy | When | Example |
|---|---|---|
| **1. Handle it here** | the function can recover | ask the user again |
| **2. Pass it back** | the caller knows better what to do | return `false`, or a special value |
| **3. Stop the program** | nothing sensible can be done | `return` from `main`, or `std::exit` |
| **4. Throw an exception** | the error has to travel far up | Chapter 27 |

**Handling it here** can mean retrying, or skipping the operation. **Don't fail silently** if the caller needs to know. A function that prints an error and carries on has told the user, but not the rest of the program.

### 4.3 Passing it back

**A `bool`** for "did it work?". **A sentinel value** is a return value reserved to mean "failed":

```cpp
#include <iostream>

// Returns 1/x, or 0.0 if x is 0.0 (0.0 is never a real answer here)
double reciprocal(double x)
{
    if (x == 0.0)
        return 0.0;
    return 1.0 / x;
}

int main()
{
    double result { reciprocal(0.0) };
    if (result == 0.0)
        std::cout << "Can't do that\n";
    else
        std::cout << result << '\n';
    return 0;
}
```

```text
Can't do that
```

⚠️ **A sentinel only works if it can't be a real answer.** For integer division every `int` is possible, so there's none to spare. **`std::optional`** (lesson 12.15) solves that properly.

**An `enum`** can say *which* error it was. The [Week 3 bank account](../Weekly%20Practice%20Builds/week3_bank_account/bank_account.h) returns `TransactionResult::insufficientFunds` and the like.

### 4.4 `cout`, `cerr` or a log?

| | For |
|---|---|
| `std::cout` | the program's normal conversation with the user, including "please try again" |
| `std::cerr` | error and status messages that aren't part of the real output, especially for tools whose output might be saved to a file |
| a **log file** | things to look at afterwards, and programs that run with nobody watching |

---

## 5. `std::cin` and Invalid Input (lesson 9.5)

### 5.1 What `>>` does, again

From [Chapter 1 §5.4](../Chapter%201/Chapter%201%20-%20C++%20Basics%20-%20Study%20Guide.md): skip leading whitespace, take the characters that fit, **leave the rest** in the buffer. If nothing fits, the extraction **fails**, the variable becomes 0, and `std::cin` goes into **failure mode**: every later extraction fails at once, until you clear it.

**Checking input fits what the program expects is input validation.** A program that copes with bad input is **robust**.

### 5.2 Four ways it goes wrong

Asking for a number from 1 to 100:

| # | Case | Typed | `x` | `std::cin` state | Fix |
|---|---|---|---|---|---|
| 1 | Valid, but **meaningless** | `500` | 500 | good | check the range, ask again |
| 2 | Valid, with **extra characters** | `12abc` | 12, leaving `abc` | good | throw away the rest of the line, or reject it |
| 3 | **Extraction fails** | `abc` | 0, leaving `abc` | **failed** | `clear()`, then `ignore`, ask again |
| 4 | **Too big** | `999999999999` | 2147483647 | **failed** | same as 3 |

### 5.3 The tools

```cpp
#include <iostream>
#include <limits>

// Throws away the rest of the current input line
void ignoreLine()
{
    std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
}
```

| Call | Does |
|---|---|
| `std::cin.ignore(n, '\n')` | discards up to `n` characters, or through the next newline |
| `std::numeric_limits<std::streamsize>::max()` | "no limit", in effect |
| `if (!std::cin)` | true if the last extraction failed |
| `std::cin.clear()` | leaves failure mode. **It doesn't remove the bad characters** |
| `std::cin.peek()` | looks at the next character without taking it |
| `std::cin.eof()` | true if the input has ended |

⚠️ **The order matters: `clear()` first, then `ignoreLine()`.** While `cin` is in failure mode, `ignore` does nothing.

### 5.4 The complete pattern

```cpp
// input: abc\n12abc\n500\n999999999999\n\n42
#include <cstdlib>
#include <iostream>
#include <limits>
#include <string_view>

void ignoreLine()
{
    std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
}

// True if there's something left on this line other than the newline
bool hasUnextractedInput()
{
    return !std::cin.eof() && std::cin.peek() != '\n';
}

int readNumber(std::string_view prompt, int min, int max)
{
    while (true)
    {
        std::cout << prompt;
        int x {};
        std::cin >> x;

        if (!std::cin)                       // cases 3 and 4
        {
            if (std::cin.eof())              // input closed: asking again can't help
                std::exit(0);
            std::cin.clear();                // back to normal...
            ignoreLine();                    // ...then drop the bad line
            std::cout << "Not a usable number\n";
            continue;
        }

        if (hasUnextractedInput())           // case 2
        {
            ignoreLine();
            std::cout << "Just the number, please\n";
            continue;
        }

        if (x < min || x > max)              // case 1
        {
            std::cout << "Out of range\n";
            continue;
        }

        return x;
    }
}

int main()
{
    int x { readNumber("> ", 1, 100) };
    std::cout << "Got " << x << '\n';
    return 0;
}
```

```text
> Not a usable number
> Just the number, please
> Out of range
> Not a usable number
> Got 42
```

**Follow each input through the code:**

- `abc`: extraction fails, so clear and drop the line.
- `12abc`: 12 is extracted, but `abc` remains.
- `500`: fine as a number, out of range.
- `999999999999`: too big, so it counts as a failure.
- *Enter on its own*: `>>` skips the newline as whitespace and keeps waiting. There's no message, and nothing breaks.
- `42`: good.

**`5.5` is case 2**: 5 is extracted and `.5` is left.

⚠️ **Why the `eof` check?** If input ends (Ctrl+Z then Enter on Windows, Ctrl+D elsewhere, or a file that runs out), every extraction fails forever, and without that check the loop never stops.

**This is close to what `getIntInRange` needs in the Week 2 build.** Try writing that from an empty function first, and come back here to compare.

### 5.5 Reject or ignore the extras?

For `12abc`, you can **ignore** the extras and accept 12, or **reject** the line. Ignoring is friendlier. Rejecting is safer when a typo matters: `5*7` read as 5 may not be what the user meant.

**Whichever you choose, clear the line** before the next question, or the leftovers become the answer to it.

---

## 6. `assert` and `static_assert` (lesson 9.6)

### 6.1 Conditions worth stating

| Term | Must be true |
|---|---|
| **Precondition** | before a piece of code runs. "`y` isn't 0" |
| **Invariant** | while it runs, or for as long as an object exists |
| **Postcondition** | after it has run |

Checking preconditions at the top of a function and leaving if they fail is nicknamed the **bouncer pattern**.

### 6.2 `assert`

An **assertion** is a condition that's true unless the program has a bug. If it's false, the program stops at once, naming the expression, file and line:

```cpp
#include <cassert>
#include <iostream>

double perItem(double total, int count)
{
    assert(count > 0 && "perItem needs at least one item");
    return total / count;
}

int main()
{
    std::cout << perItem(10.0, 4) << '\n';
    return 0;
}
```

```text
2.5
```

Calling `perItem(10.0, 0)` ends the program with something like:

```
Assertion failed: count > 0 && "perItem needs at least one item", file main.cpp, line 6
```

**The `&& "message"` trick:** a string literal counts as true, so it doesn't affect the condition, and it appears in the output.

**It beats a comment**, because a comment can be wrong and nobody notices.

### 6.3 `NDEBUG`

**Assertions are for development.** If the macro `NDEBUG` is defined, `assert` disappears completely. Release builds in many IDEs define it. With g++, use `-DNDEBUG`.

⚠️ **Never put needed work inside an `assert`.** `assert(openFile());` doesn't open the file in a release build.

### 6.4 `static_assert`

Checked **while compiling**, so a failure is a compile error and there's no cost at runtime:

```cpp
static_assert(sizeof(int) >= 4, "int must be at least 4 bytes");
static_assert(sizeof(long long) == 8);        // the message is optional since C++17
```

It's a keyword, so there's no header. The condition must be a constant expression. **Prefer it to `assert` whenever the condition can be known at compile-time.**

### 6.5 Assertion or error handling?

| | `assert` | Error handling |
|---|---|---|
| **For** | things that **should never happen** in correct code | things that **can** happen in normal use |
| **Who fixes it** | the programmer | the program |
| **In release builds** | gone | still there |

**Never use `assert` to check user input.** In a release build there'd be no check at all.

Using both is reasonable: assert so you notice in development, and handle it in case one gets through.

⚠️ `assert` stops the program with no cleanup, so use it where nothing would be damaged, such as a half-written file.

---

## 7. Common Mistakes

| Mistake | Result | Fix |
|---|---|---|
| `ignore` before `clear` | nothing is discarded, infinite loop | `clear()` first |
| `clear()` without `ignore` | the same bad text fails again, infinite loop | drop the line too |
| No check for end of input | infinite loop when input closes | `std::cin.eof()` |
| Testing only the happy path | bugs reach the user | try each case in §5.2 |
| Checking the range but not `!std::cin` | `abc` is treated as 0 | check extraction first |
| A sentinel that can be a real answer | errors look like results | `std::optional` or a separate status |
| `assert(readFile())` | the work vanishes in release | do the work, then assert the result |
| `assert` on user input | no protection in release | `if`, and ask again |
| Printing an error inside a calculating function | can't be reused or tested | return the error |

---

## 8. Key Takeaways

- Test small units early, keep the tests, and make them check themselves.
- Aim for full **branch** coverage, and try loops at **0, 1 and 2**.
- Test by category: negative, zero, positive, boundary, huge.
- Handle an error where you know what to do about it. Otherwise pass it back.
- Input can be **meaningless, have extras, fail, or be too big**. Handle all four.
- After a failure: **`clear()`, then `ignore`.**
- Put the validation loop in one function and reuse it.
- `assert` documents and enforces what must be true, in debug builds.
- `static_assert` does it at compile-time, for free.
- **Asserts catch your bugs. Error handling copes with the world.**

---

## 9. Glossary

| Term | Definition |
|---|---|
| **Assertion** | A condition that's true unless there's a bug |
| **Branch coverage** | The share of branches your tests take |
| **Code coverage** | How much of the code your tests run |
| **EOF** | End of file: no more input |
| **Failure mode** | The state in which `std::cin` ignores requests until cleared |
| **Happy / sad path** | Execution without / with errors |
| **Input validation** | Checking that input is what the program expects |
| **Integration test** | A test of several units together |
| **Invariant** | A condition that stays true while something runs or exists |
| **`NDEBUG`** | The macro that switches `assert` off |
| **Non-recoverable error** | One the program can't continue after |
| **Postcondition / precondition** | Must be true after / before some code |
| **Robust** | Copes well with errors |
| **Scope creep** | Growth beyond the original plan |
| **Sentinel value** | A return value reserved for a special meaning |
| **`static_assert`** | An assertion checked at compile-time |
| **Unit test** | A test of one small piece in isolation |

---

## 10. Questions to Test Your Understanding

1. How many tests does this need for full branch coverage? Name them, and add the ones you'd want anyway.

   ```cpp
   bool isAdult(int age)
   {
       if (age >= 18)
           return true;
       return false;
   }
   ```

   <details>
   <summary>Answer</summary>

   **Two**: one with `age >= 18` and one below, such as 30 and 10. Better: **17 and 18**, the values either side of the boundary, because they'd catch `>` written for `>=`. Add 0 and a negative number to see what you want to happen.

   </details>

2. For `int x {}; std::cin >> x;`, give the value of `x`, the state of `cin`, and what's left in the buffer for: (a) `7 8` (b) `x7` (c) `-2.5`

   <details>
   <summary>Answer</summary>

   - (a) `x` is 7, good, ` 8` and a newline left
   - (b) `x` is 0, **failed**, `x7` and a newline left
   - (c) `x` is -2, good, `.5` and a newline left

   </details>

3. What happens here if the user types `hello`?

   ```cpp
   int x {};
   while (x < 1 || x > 10)
   {
       std::cout << "1 to 10: ";
       std::cin >> x;
   }
   ```

   <details>
   <summary>Answer</summary>

   An **infinite loop**, printing the prompt forever. Extraction fails, `x` becomes 0, and `cin` stays in failure mode with `hello` still in the buffer, so each later extraction fails immediately. It needs `clear()` and then `ignoreLine()`.

   </details>

4. Why does the order `std::cin.clear(); ignoreLine();` matter?

   <details>
   <summary>Answer</summary>

   `ignore` is an input operation too, and all of those fail while `cin` is in failure mode. In the wrong order, nothing is discarded, then the state is cleared, and the same bad characters make the next extraction fail.

   </details>

5. `assert` or error handling? (a) the file the user named doesn't exist (b) a private helper is passed a negative index (c) the user enters a negative age (d) `int` must be 32 bits (e) after sorting, the first element should be no greater than the last

   <details>
   <summary>Answer</summary>

   - (a) error handling
   - (b) `assert`: only your own code calls it, so it's a bug
   - (c) error handling
   - (d) `static_assert(sizeof(int) == 4);`
   - (e) `assert`: a postcondition

   </details>

6. What's wrong with `assert(++attempts < 5);`?

   <details>
   <summary>Answer</summary>

   It has a **side effect**. With `NDEBUG` defined the whole line disappears, and `attempts` is never increased, so the release build behaves differently from the debug build. Write `++attempts;` and then `assert(attempts < 5);`. If it's about a user's attempts, it should be ordinary logic and not an assert at all.

   </details>

7. `int findIndex(char c)` returns the position of a letter, or `-1` if it isn't there. Is `-1` a good sentinel? What about a function that returns a temperature?

   <details>
   <summary>Answer</summary>

   For an index, **yes**: positions are never negative. For a temperature, **no**: −1 is a perfectly good temperature. Use `std::optional<double>`, or return a success flag separately.

   </details>

8. A function computes an average and has a loop over the values. Which three tests come from the 0, 1, 2 rule, and which one is most likely to find a bug?

   <details>
   <summary>Answer</summary>

   No values, one value, two values. **No values**: the sum is 0, the count is 0, and it divides by zero.

   </details>

9. Which of the six inputs `abc`, `12abc`, `5.5`, `-3`, `999999999999` and Enter does each check in §5.4 catch, for a range of 1 to 100?

   <details>
   <summary>Answer</summary>

   - `!std::cin`: `abc` and `999999999999`
   - `hasUnextractedInput()`: `12abc` and `5.5`
   - the range check: `-3`
   - none needed: Enter is skipped as whitespace, and `>>` keeps waiting

   </details>

10. Your function prints `"Error: bad value"` and returns 0 when its argument is invalid. Give two reasons to change it.

    <details>
    <summary>Answer</summary>

    The **caller can't tell** 0 the error from 0 the result, so it carries on with a wrong value. And the function decides **how errors are shown**, so it can't be used anywhere that shouldn't print. Return something the caller can check, and let the caller decide.

    </details>

---

## 11. Practice Ideas for Your Own Files

1. Write `ignoreLine`, `hasUnextractedInput` and a `readNumber` from memory. Run all six Week 2 inputs against it.
2. Take a function from an earlier chapter (`isPrime`, `isLeapYear`) and write an automated test for it. Then break the function on purpose and check the test notices.
3. The chapter quiz: add full input handling to a Hi-Lo game. It's most of the [Week 2 build](../Weekly%20Practice%20Builds/week2_guessing_game/main.cpp).
4. Add an `assert` to a function of yours, trigger it, and read the message. Compile again with `-DNDEBUG` and watch it vanish.

---

## 12. Where This Goes Next

- **[Chapter 3](../Chapter%203/Chapter%203%20-%20Debugging%20C++%20Programs%20-%20Study%20Guide.md)**: what to do once a test fails.
- **[Chapter 8](../Chapter%208/Chapter%208%20-%20Control%20Flow%20-%20Study%20Guide.md)**: `while (true)`, `continue` and early returns, which §5.4 is built from.
- **[Chapter 12](../Chapter%2012/Chapter%2012%20-%20References%20and%20Pointers%20-%20Study%20Guide.md)**: `std::optional`, the proper way to return "no answer".
- **[Chapter 14](../Chapter%2014/Chapter%2014%20-%20Introduction%20to%20Classes%20-%20Study%20Guide.md)**: class invariants, §6.1's idea applied to objects.
- **Chapter 27** (Week 5): exceptions.

---

*End of Chapter 9. Test small pieces, at their edges, with tests that check themselves. Expect users to type anything, and handle all four kinds of bad input in one reusable function: clear the state, drop the line, ask again. Use `assert` for things that can't happen unless you've made a mistake, and real error handling for things that can.*
