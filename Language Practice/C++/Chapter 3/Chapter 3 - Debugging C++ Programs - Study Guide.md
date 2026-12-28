# LearnCpp: Modern C++
## Chapter 3 — Debugging C++ Programs
**Source:** [learncpp.com, Chapter 3](https://www.learncpp.com/#Chapter3), lessons 3.1 to 3.10 and the chapter quiz
**In the plan:** Wednesday, December 30, Week 1 ([Learning Plan](../Learning%20Plan.md))

---

**There's almost no new C++ in this chapter. It's about method.** Everyone writes bugs. What separates a ten-minute fix from a lost evening is whether you search for the cause or guess at it.

| § | Topic | Lessons |
|---|---|---|
| **§1–§3** | **Thinking**: kinds of error, the process, how to narrow a search | 3.1–3.3 |
| **§4–§5** | **Low-tech tools**: comments, print statements, logs | 3.4–3.5 |
| **§6–§9** | **The debugger**: stepping, breakpoints, watches, the call stack | 3.6–3.9 |
| **§10** | **Prevention**: refactoring, defensive code, tests, static analysis | 3.10 |

**The one habit to take away:** change *one* thing at a time, for a *reason*, and check whether the reason was right. Changing random things until it works leaves you with a program you don't understand.

**Learn the debugger today, on a program that already works.** The learning plan's Week 1 checkpoint asks for exactly this: *"can you write a multi-file program and find a bug with the debugger?"* This guide is shorter than the others so you have time to practice (§13).

**About this guide.** Written in its own words with its own examples. Programs were compiled with g++ 13.2 (`-std=c++20 -Wall -Wextra`), and the outputs shown are real. Points beyond the lessons are marked *(context)*.

---

## 1. Syntax and Semantic Errors (lesson 3.1)

| | Syntax error | Semantic error |
|---|---|---|
| **What** | The code breaks the grammar | The grammar is fine, the **meaning** is wrong |
| **Caught by** | the compiler, always | sometimes the compiler, often nobody |
| **Example** | missing `;`, unmatched `{` | dividing by zero, using `-` where you meant `+` |

**Some semantic errors are caught by the compiler**, such as undeclared names and mismatched types:

```cpp
// does not compile: grammatically fine, but the meaning is wrong
int main()
{
    int x { 5 };
    5 = x;              // can't assign to 5
    return "hello";     // text isn't an int
}
```

**The rest show up only when you run it:** a crash, a wrong answer, undefined behavior, or a program that does precisely what you wrote and not what you meant. The last kind is a **logic error**.

```cpp
#include <iostream>

int add(int x, int y)
{
    return x - y;       // compiles perfectly
}

int main()
{
    std::cout << "5 + 3 = " << add(5, 3) << '\n';
    return 0;
}
```

```text
5 + 3 = 2
```

---

## 2. The Debugging Process (lesson 3.2)

**A bug** is any mistake that stops a program working as intended. **Debugging** is finding and removing them. The steps:

1. **Find the root cause.** Which code is actually wrong? Often it isn't where the symptom shows.
2. **Understand it.** *Why* is it wrong?
3. **Decide on a fix.**
4. **Repair it.**
5. **Retest**: is the problem gone, and is everything else still working?

**On the program above:** (1) `add` receives 5 and 3, which is right, and returns 2, which is wrong, so the bug is inside `add`. (2) It subtracts. (3) Change `-` to `+`. (4) Do it and rebuild. (5) Check `5 + 3`, and a few more: `0 + 0`, `-2 + 5`.

⚠️ **Steps 2 and 5 are the ones people skip.** Skip 2 and you patch a symptom. Skip 5 and the fix brings a new bug.

**If you're asking someone for help**, bring: what you expected, what happened, the smallest program that shows it, the exact input, and the exact error text.

---

## 3. A Strategy for Debugging (lesson 3.3)

### 3.1 Two ways to look

**Code inspection** means reading the code and reasoning about it. It works for small programs when you have a good idea where to look. It scales badly, and it's easy to read what you meant instead of what you wrote.

**Observing the running program** scales better:

1. **Reproduce the problem.** You need steps that make it happen reliably. A bug you can't trigger is one you can't confirm you've fixed.
2. **Collect information** from the running program.
3. **Narrow down** where it goes wrong, and repeat.

**If it only happens sometimes,** suspect uninitialized variables, other undefined behavior, or something that differs between runs, such as input, time or random numbers.

### 3.2 Narrow it like a number-guessing game

At any point in a program, you can ask: **is the state still right here?**

- **Right here:** the bug is later.
- **Wrong already:** the bug is earlier.

Pick a point about **halfway** through the suspicious part. Each check rules out half of what remains. A thousand steps take about ten checks, which is why this beats starting at the top. *(It's binary search. You'll use the same idea in the Week 2 guessing game's stretch goal.)*

```
correct ──────────── ? ──────────── wrong
input                ▲              output
              check here first
```

**Good points to check** are the joints between functions: what went in, and what came out. Chapter 2's advice to write small functions with clear inputs and outputs pays off here.

**You can often do better than halfway.** Go straight to the most likely place first, especially the code you changed last.

---

## 4. Basic Tactics (lesson 3.4)

### 4.1 Comment code out

Remove a piece and see what changes:

| After commenting out `f()` | Conclusion |
|---|---|
| The problem disappears | `f()` is probably involved |
| The problem is the same | `f()` probably isn't. Move on |
| A different problem appears | `f()` does something the rest needs. Put it back |

⚠️ **Keep track of what you've commented out.** Forgetting to restore a line adds a bug. Commit to git before you start, and `git diff` shows every leftover.

### 4.2 Check the flow: is this code being reached?

Put a message at the top of each function:

```cpp
#include <iostream>

int getValue()
{
std::cerr << "getValue() called\n";     // not indented: easy to find and remove
    return 4;
}

int main()
{
std::cerr << "main() called\n";
    std::cout << getValue() << '\n';
    return 0;
}
```

If `getValue() called` never appears, that's your answer. One classic cause: writing `getValue` without `()`. It compiles, `getValue` never runs, and `1` is printed. (g++ warns that the address will never be NULL. Read your warnings.)

**Use `std::cerr` for debugging output, not `std::cout`:**

- `cout` is buffered. If the program crashes, messages still in the buffer are lost and you'll think the crash came earlier than it did.
- `cerr` is unbuffered, so every message appears at once.
- They're separate streams, so you can send debug text elsewhere: `./app 2> debug.txt`.

### 4.3 Check the values

Print variables at the joints. Start at the output, where you know it's wrong, and work back to where it was last right:

```cpp
// input: 4 3
#include <iostream>

int add(int x, int y)
{
std::cerr << "add(): x=" << x << " y=" << y << '\n';
    return x + y;
}

int main()
{
    int x {};
    int y {};
    std::cin >> x >> y;
std::cerr << "main(): x=" << x << " y=" << y << '\n';

    std::cout << "The answer is: " << add(x, 5) << '\n';
    return 0;
}
```

```text
The answer is: 9
```

The two debug lines read `main(): x=4 y=3` and then `add(): x=4 y=5`. `y` was right in `main` and wrong in `add`, so the mistake is **in the call between them**: `add(x, 5)` should be `add(x, y)`.

**That's the whole technique:** find two neighboring points where one is right and the next is wrong.

### 4.4 Why not do this forever

Print statements clutter the code and the output, have to be added and then removed (each edit is a chance to break something), and usually can't be reused. They're quick and they work everywhere, so use them for small jobs. Use a debugger for the rest.

---

## 5. More Tactics (lesson 3.5)

### 5.1 Debug code you can switch off

```cpp
#include <iostream>

// #define ENABLE_DEBUG       // uncomment to see the debug output

int getValue()
{
#ifdef ENABLE_DEBUG
std::cerr << "getValue() called\n";
#endif
    return 4;
}

int main()
{
    std::cout << getValue() << '\n';
    return 0;
}
```

```text
4
```

It saves adding and removing lines, at the cost of even more clutter. In a multi-file program the `#define` goes in a header that every file includes. *(Or define it from the command line, with no edit at all: `g++ -DENABLE_DEBUG main.cpp`.)*

### 5.2 Logging

A **log** is a time-ordered record of what happened, usually written to a file. Benefits: it's out of the way of normal output, it's still there after the program ends, and someone else can send you theirs. `std::clog` exists for this, though real projects use a library such as **plog** or **spdlog**, which adds timestamps and levels you can turn up or down.

**You don't need one yet.** Know that they exist.

---

## 6. The Debugger: Stepping (lesson 3.6)

### 6.1 What it does

A **debugger** pauses your running program so you can look around. **Program state** is everything the program is keeping track of: variable values, which functions have been called, and where execution has got to.

⚠️ **Build in debug configuration.** A release build is optimized, so lines are merged and reordered and variables disappear. With g++, that means **`-g`** and no `-O2`:

```
g++ -std=c++20 -Wall -Wextra -g -O0 *.cpp -o app
```

**Your VS Code build task** (`.vscode/tasks.json`) already passes `-g`, so debugging works. It has two gaps: it builds only the open file (`${file}`), and it doesn't pass `-std=c++20`, `-Wall` or `-Wextra`. Add those three to its `args` list and the compiler starts reporting much of what this chapter hunts for by hand. For programs with several files, use the command above.

### 6.2 The commands

| Command | What it does | VS Code / Visual Studio |
|---|---|---|
| **Start / Continue** | Run until a breakpoint or the end | **F5** |
| **Step over** | Run the next statement. **Function calls run completely** | **F10** |
| **Step into** | Run the next statement. **If it's a call, go inside** | **F11** |
| **Step out** | Finish the current function and pause in the caller | **Shift+F11** |
| **Toggle breakpoint** | Pause here every time | **F9** |
| **Run to cursor** | Run to this line, once | right-click menu (Visual Studio also has Ctrl+F10) |
| **Stop** | End the session | **Shift+F5** |

⚠️ **The highlighted line hasn't run yet.** It's the *next* one. This confuses everybody at first: you're looking at `x = 5;` and `x` still holds the old value.

### 6.3 Into, over or out?

- **Into** when the function is a suspect.
- **Over** when you trust it, or it's from the library.
- **Out** when you've seen enough, or you stepped into something by accident. A line with `std::cout <<` can take you inside the library's `operator<<`. Step out, and next time step over.

**There's no "step back" in most debuggers.** Go too far and you restart. That's normal, and cheap with a breakpoint.

**Output not appearing while you step?** `cout` is buffered. While debugging, you can add this at the top of `main`, and take it out later because it slows output:

```cpp
#include <iostream>

int main()
{
    std::cout << std::unitbuf;     // flush after every output (debugging only)
    std::cout << "visible right away\n";
    return 0;
}
```

```text
visible right away
```

---

## 7. Running and Breakpoints (lesson 3.7)

**You won't step through a program from the first line.** Run at full speed to the interesting part, then step.

| | Run to cursor | Breakpoint |
|---|---|---|
| **Stops** | once | **every time** the line is reached |
| **Lasts** | this run only | until you remove it |
| **Best for** | a quick jump forward | a line reached many times, or a session you'll restart |

**If a function is called three times**, a breakpoint inside it stops three times. Press Continue between them.

*(Context: both editors have **conditional breakpoints**. Right-click the breakpoint and give an expression such as `i == 500`. Once you have loops, it's the best feature in the debugger.)*

**If a breakpoint is never hit**, that's information: the code isn't being reached. Check that you built in debug mode and that the build is up to date first.

### Set next statement

Drag the marker, or use *Jump to cursor* / *Set next statement*, to change where execution resumes. You can skip a call or run a line again.

⚠️ **It moves the position and nothing else.** Variables keep their current values, so jumping back isn't undoing. And never jump into a **different function**: that's undefined behavior and probably a crash.

---

## 8. Watching Variables (lesson 3.8)

| Way to look | Use |
|---|---|
| **Hover** over a variable in the code | a quick check |
| **Locals** (called *Variables* in VS Code) | everything in scope in this function. **Look here first** |
| **Watch window** | things you want in view as you step, including **expressions** |

**A watch can be an expression**: `x + 2`, `total / count`, `x == y`. It's evaluated with the *current* values, so run to the line you care about first.

**Out-of-scope variables** show as unavailable and come back when their scope does.

*(Context: some debuggers can break when a variable's value changes. Visual Studio calls it a **data breakpoint**. It answers "who keeps changing this?")*

---

## 9. The Call Stack (lesson 3.9)

**The call stack lists the functions that are active right now**, most recent on top. Calling adds an entry, returning removes it.

```cpp
#include <iostream>

void a()
{
    std::cout << "a() called\n";     // line 5
}

void b()
{
    std::cout << "b() called\n";     // line 10
    a();                             // line 11
}

int main()
{
    a();                             // line 16
    b();                             // line 17
    return 0;                        // line 18
}
```

```text
a() called
b() called
a() called
```

With breakpoints on lines 5 and 10, the stack at each stop is:

| Stop | Stack, top to bottom | Reads as |
|---|---|---|
| 1st | `a` line 5, `main` line 16 or 17 | main called a |
| 2nd | `b` line 10, `main` line 17 or 18 | main called b. `a` is gone: it returned |
| 3rd | `a` line 5, `b` line 11 or 12, `main` | main called b, which called a |

- The **top** entry's line is where you are now.
- The others show where that function will carry on, so some debuggers show the call's line and others show the next one.

**What it's for:** *how did I get here?* The first and third stops are on the same line, and only the stack tells them apart. When a function gets a bad argument, **click the entry below it** to see the caller's variables at the moment of the call.

---

## 10. Finding Issues Before They Become Problems (lesson 3.10)

### 10.1 Habits

- Follow best practices, and don't code when you're exhausted.
- Know the language's common pitfalls. Each of these guides has a table of them.
- Keep functions short and to one task.
- Prefer the standard library to writing your own.
- Comment freely.
- **Turn warnings on and read them**: `-Wall -Wextra`.

### 10.2 Refactoring

**Refactoring** is improving a program's structure without changing its behavior. Split a function when it grows too long or does too much.

⚠️ **Change behavior or structure, never both at once.** Make one kind of change, test, then the other. Mix them and you can't tell which one broke it.

### 10.3 Defensive programming

Think about how the code could be misused, by users or other programmers, and handle it. Users will type letters where you asked for a number. Chapter 9 is about this.

### 10.4 Test your functions

Write a small function that checks another one:

```cpp
#include <iostream>

int add(int x, int y)
{
    return x + y;
}

void testAdd()
{
    std::cout << "add tests, expect 2 0 0 -4: ";
    std::cout << add(1, 1) << ' '
              << add(-1, 1) << ' '
              << add(0, 0) << ' '
              << add(-2, -2) << '\n';
}

int main()
{
    testAdd();
    return 0;
}
```

```text
add tests, expect 2 0 0 -4: 2 0 0 -4
```

Keep it and rerun it after each change. That's a basic **unit test**. The PASS/FAIL checks in the [weekly builds](../Weekly%20Practice%20Builds/README.md) from Week 3 on are the grown-up version, and Chapter 9 continues the topic.

### 10.5 Constraints and static analysis

- **Constraints** are checks built into the code that complain when an assumption is false: `assert` and `static_assert` (lesson 9.6).
- **Static analysis tools** (*linters*) read your source without running it and flag suspicious code. Free ones: **clang-tidy**, **cppcheck**, **SonarLint** (now SonarQube for IDE). Most plug into VS Code.

**The earlier a bug is caught, the cheaper it is:** while typing, then compiling, then testing, then after someone else is using it.

---

## 11. Common Mistakes

| Mistake | Why it hurts | Instead |
|---|---|---|
| Changing things at random | you don't know what fixed it, or whether it did | form a guess, test it |
| Changing several things at once | no way to tell which mattered | one at a time |
| Fixing the symptom | the cause is still there | ask why until you reach the first wrong value |
| Debugging the release build | variables missing, lines jumping | `-g -O0` |
| Debugging an old build | your edits aren't in it | save and rebuild first |
| Debug output through `cout` | lost in a crash | `std::cerr` |
| Leaving debug lines behind | clutter, or wrong output | don't indent them, and check `git diff` |
| Thinking the marked line has run | values look one step behind | it's the *next* line |
| Stepping into library code | lost in strange files | step out, then use step over |
| Ignoring warnings | the compiler already found it | treat them as errors |

---

## 12. Key Takeaways

- The compiler finds all **syntax** errors and some **semantic** ones. Logic errors are yours to find.
- **Find, understand, decide, repair, retest.**
- **Reproduce it first.** Then narrow it down, halving the suspicious region with each check.
- The bug sits between the last point where things are right and the first where they're wrong.
- Comments and `std::cerr` handle small jobs. The debugger scales.
- Debug build first. **F9** breakpoint, **F5** run, **F10** over, **F11** into, **Shift+F11** out.
- The highlighted line is the **next** to run.
- Locals first, then watches. Watches take expressions.
- The **call stack** answers "how did I get here?".
- Refactor and change behavior in **separate** steps.
- Small functions, warnings on, tests kept: fewer bugs to find.

### Glossary

| Term | Definition |
|---|---|
| **Breakpoint** | A marker that pauses the program each time a line is reached |
| **Bug** | An error that stops a program working as intended |
| **Call stack** | The list of functions currently active |
| **Code inspection** | Finding a bug by reading |
| **Debugger** | A tool that controls a running program and shows its state |
| **Defensive programming** | Anticipating misuse and handling it |
| **Execution marker** | The arrow or highlight on the next statement to run |
| **Log** | A record of events, usually time-stamped |
| **Logic error** | Valid code that does the wrong thing |
| **Program state** | Variable values, active functions and the current position |
| **Refactoring** | Restructuring without changing behavior |
| **Reproduction steps** | Exact steps that make the problem happen |
| **Semantic error** | Grammatically valid code with a wrong meaning |
| **Static analysis** | Examining source for problems without running it |
| **Stepping** | Running a program statement by statement |
| **Unit test** | A check of one small piece of code |
| **Watch** | A variable or expression whose value the debugger keeps showing |

---

## 13. Practice: One Hour with the Debugger

Reading about a debugger teaches very little. Do these at the keyboard.

**Exercise 1: learn the buttons.** Paste §9's program into a file. Set breakpoints on lines 5 and 10, press F5, and watch the call stack at each of the three stops. Then restart and try F11 on `a();`, and again with F10.

**Exercise 2: a planted bug.** This should print `Average: 4`. Don't fix it by reading. Use the debugger to find the *first* wrong value.

```cpp
#include <iostream>

int sum(int a, int b, int c)
{
    int total { a + b };
    total = total + b;
    return total;
}

int average(int a, int b, int c)
{
    return sum(a, b, c) / 3;
}

int main()
{
    std::cout << "Average: " << average(2, 3, 7) << '\n';
    return 0;
}
```

```text
Average: 2
```

<details>
<summary>What you should have found</summary>

Step into `average`, then into `sum`. The parameters are 2, 3, 7, all correct. After the first line `total` is 5, correct. After the second it's **8**, and it should be 12. That's the first wrong value, so the bug is on that line: it adds `b` again instead of `c`. The compiler had a hint too: `-Wextra` warns that parameter `c` is unused.

</details>

**Exercise 3: the plan's debugger task.** In the [Week 1 build](../Weekly%20Practice%20Builds/week1_unit_converter/main.cpp), set a breakpoint in `celsiusToFahrenheit`, run, and check the call stack and the parameter's value.

---

## 14. Questions to Test Your Understanding

1. Classify each as a syntax error, a semantic error the compiler catches, or one it doesn't: (a) a missing `}` (b) `int x { "hi" };` (c) printing the area where the perimeter was asked for (d) using an undeclared variable

   <details>
   <summary>Answer</summary>

   - (a) syntax
   - (b) semantic, caught: text can't initialize an `int`
   - (c) semantic, **not** caught: a logic error
   - (d) semantic, caught

   </details>

2. What's the difference between step into and step over when the next line is `x = 5;`? When it's `x = compute();`?

   <details>
   <summary>Answer</summary>

   For `x = 5;` there's **no difference**, since there's no function to enter. For `x = compute();` step into goes to the first line of `compute`, and step over runs all of `compute` and pauses on the line after.

   </details>

3. A program prints the right names in the wrong order. It calls `getNames()`, `sortNames()`, `printNames()`. Where do you check first, and what does each result tell you?

   <details>
   <summary>Answer</summary>

   Check the names **between `sortNames` and `printNames`**. If they're already in the wrong order, the bug is in `sortNames` (or earlier). If they're right, `printNames` is printing them wrongly. The symptom is about order, so `sortNames` is the most likely, and this one check settles which side it's on.

   </details>

4. Why is `std::cerr` better than `std::cout` for finding a crash?

   <details>
   <summary>Answer</summary>

   `cout` is buffered, so messages may not have reached the screen when the program crashes. They're lost, and the crash looks earlier than it was. `cerr` is unbuffered, so the last message you see really was the last one reached.

   </details>

5. You set a breakpoint in a function and it's never hit. Give three possible reasons.

   <details>
   <summary>Answer</summary>

   Any three of: the function is never called (missing parentheses, or a condition skips it), the program crashed or exited first, it's a release build, the running program is older than the source, or it's waiting for input.

   </details>

6. A bug appears about one run in ten with the same input. What kind of cause do you suspect, and what do you do first?

   <details>
   <summary>Answer</summary>

   Undefined behavior, most likely an **uninitialized variable**. Compile with `-Wall -Wextra` and read the warnings, and check that every variable has an initializer. Also look for anything that really does vary between runs, such as random numbers or the time.

   </details>

7. Your call stack shows `getTax` on top, then `getTotal`, then `main`. `getTax` has received a price of `-1`. What do you click, and why?

   <details>
   <summary>Answer</summary>

   **`getTotal`**, the caller. That shows its variables and the line of the call, so you can see where `-1` came from. If it was already wrong there, look at `main` next.

   </details>

8. Why shouldn't you tidy up a function while you're fixing a bug in it?

   <details>
   <summary>Answer</summary>

   Then two things changed. If something breaks, you can't tell whether it was the fix or the tidying, and if the bug goes away you don't know why. Fix, test, commit. Then refactor, and test again.

   </details>

9. You used "set next statement" to jump back above `x = x + 1;` and ran it again. `x` started at 5. What's its value now?

   <details>
   <summary>Answer</summary>

   **7.** Jumping changes only the position. The first run made `x` 6 and that stays, and the second adds another 1. It isn't a step back.

   </details>

---

## 15. Where This Goes Next

- **[Chapter 2](../Chapter%202/Chapter%202%20-%20Functions%20and%20Files%20-%20Study%20Guide.md)**: small functions (§6) are what make bugs easy to corner, and its §8.2 table covers build errors, which no debugger can help with.
- **[Chapter 9](../Chapter%209/Chapter%209%20-%20Error%20Detection%20and%20Handling%20-%20Study%20Guide.md)**: the sequel. Testing, common semantic errors, handling bad input, and `assert`.
- **Lesson 0.9** covers debug and release builds, and **0.11** covers warnings, if your setup needs another look.
- **Your mistakes log**: the Sunday review reads through it. For each bug, write the symptom, the cause, the fix, and what would have caught it sooner.

---

*End of Chapter 3. Debugging is a search. Reproduce the problem, find a point where the program is still right and one where it's wrong, and close the gap. Print statements and commented-out code work for small gaps. Breakpoints, stepping, watches and the call stack do it without touching the code. The cheapest bugs are still the ones that small functions, warnings and tests catch before you go looking.*
