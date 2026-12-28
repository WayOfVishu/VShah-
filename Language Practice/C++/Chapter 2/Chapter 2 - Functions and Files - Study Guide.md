# LearnCpp: Modern C++
## Chapter 2 — C++ Basics: Functions and Files
**Source:** [learncpp.com, Chapter 2](https://www.learncpp.com/#Chapter2), lessons 2.1 to 2.13 and the chapter quiz
**In the plan:** Tuesday, December 29, Week 1 ([Learning Plan](../Learning%20Plan.md))

---

**Chapter 1 put everything in `main`. This chapter breaks programs into pieces**, first into functions, then into files. It has two halves:

| § | Half | Lessons |
|---|---|---|
| **§1–§6** | **Functions**: calling them, returning values, passing values in, and where their variables live | 2.1–2.6 |
| **§7–§12** | **Files**: declarations, several `.cpp` files, namespaces, the preprocessor, header files and header guards | 2.7–2.12 |
| **§13** | **Design**: how to go from an idea to a program | 2.13 |

**The second half is where most beginners get stuck**, because the errors come from the build process and not from the logic. One picture explains nearly all of it:

```
main.cpp ──preprocess──► translation unit ──compile──► main.o ─┐
                                                               ├─link──► program
add.cpp  ──preprocess──► translation unit ──compile──► add.o ──┘
```

1. **Each `.cpp` file is compiled alone**, and the compiler remembers nothing from one file to the next.
2. So a file must contain a **declaration** of everything it uses. Header files are a tidy way to supply them.
3. The **linker** then matches each use with its one **definition**.

Keep asking which stage is complaining. **"I don't know this name" is the compiler: a declaration is missing. "Unresolved" or "undefined reference" is the linker: a definition is missing.**

**About this guide.** Written in its own words with its own examples. Every program was compiled with g++ 13.2 (`-std=c++20 -Wall -Wextra`), and the outputs shown are real. Points beyond the lessons are marked *(context)*.

---

## 1. Introduction to Functions (lesson 2.1)

### 1.1 The shape of a function

```cpp
#include <iostream>

void printLine()                 // header: return type, name, parameters
{                                // body starts
    std::cout << "----------\n";
}                                // body ends

int main()
{
    printLine();                 // a function call
    std::cout << "  Report\n";
    printLine();                 // call it again
    return 0;
}
```

```text
----------
  Report
----------
```

| Term | Meaning |
|---|---|
| **Function call** | An expression that tells the CPU to pause here and run another function |
| **Caller** | The function that makes the call |
| **Callee** | The function being called |
| **Function header** | The first line: return type, name, parameters |
| **Function body** | The braces and everything inside |
| **User-defined function** | One you write yourself |

### 1.2 What a call does

The CPU puts a bookmark at the call, jumps to the function, runs it, and comes back to the bookmark. Functions can call functions that call functions, and each one returns to wherever it was called from.

### 1.3 Two traps

⚠️ **Don't forget the parentheses.** `printLine;` doesn't call anything. The compiler gives a warning at most.

⚠️ **C++ has no nested functions.** You can't define a function inside another one:

```cpp
// does not compile
int main()
{
    void inner()
    {
    }
    return 0;
}
```

**`foo`** is a placeholder name used in examples when the name doesn't matter.

---

## 2. Return Values (lesson 2.2)

### 2.1 Sending a value back

Two things make a function return a value: a **return type** other than `void`, and a **return statement**.

```cpp
#include <iostream>

int getWidth()
{
    return 12;                       // this value goes back to the caller
}

int main()
{
    std::cout << getWidth() << '\n';        // the call is replaced by 12
    std::cout << getWidth() + 3 << '\n';    // usable in any expression
    getWidth();                             // legal: the value is ignored
    return 0;
}
```

```text
12
15
```

The caller receives a **copy** of the value. This is **return by value**. A `return` also **ends the function immediately**.

### 2.2 A returned value has to be caught

A common first bug: calling the function twice when you meant to use its result twice.

```cpp
// input: 5
#include <iostream>

int getValue()
{
    int input {};
    std::cin >> input;
    return input;
}

int main()
{
    int num { getValue() };              // call once, keep the result
    std::cout << num << " doubled is " << num * 2 << '\n';
    return 0;
}
```

```text
5 doubled is 10
```

If you wrote `getValue()` in both places in that last line, the user would be asked for **two** numbers.

### 2.3 Every path must return

```cpp
// undefined behavior: nothing is returned (g++ warns: no return statement)
#include <iostream>

int getValueUB()
{
    int input {};
    std::cin >> input;
}

int main()
{
    std::cout << getValueUB() << '\n';
    return 0;
}
```

A non-`void` function that reaches its end without returning causes **undefined behavior**. Compilers usually warn, and don't have to. Once you have `if` statements, check that *every* route returns.

**`main` is the one exception**: leave out its `return` and it returns 0. Write it anyway.

### 2.4 Status codes

`main`'s return value goes to the operating system.

| Value | Meaning |
|---|---|
| `0` or `EXIT_SUCCESS` | ran normally |
| `EXIT_FAILURE` | didn't |

The two names come from `<cstdlib>`. Other numbers aren't guaranteed to be portable. **C++ doesn't allow you to call `main` yourself.**

### 2.5 The limits, and DRY

- **A function returns one value.** Later chapters show ways to return more (structs in Chapter 13, output parameters in Chapter 12).
- **What that value means is up to the author**, so say it in a comment: a result, an error code, a count.

**DRY: "Don't Repeat Yourself".** If you're copying and pasting code, make it a function. Repeated code has to be fixed in every place it was pasted, and one always gets missed. The joking opposite is WET, "Write Everything Twice".

---

## 3. Void Functions (lesson 2.3)

A `void` function does something and returns nothing.

```cpp
void greet()
{
    std::cout << "Hi\n";
}           // returns to the caller automatically: no return statement needed
```

- **Don't put `return;` at the end.** It's redundant.
- **You can't use a void call where a value is needed**, and you can't return a value from one:

```cpp
// does not compile: greet() has no value to print
#include <iostream>
void greet() { std::cout << "Hi\n"; }
int main()
{
    std::cout << greet();
    return 0;
}
```

```cpp
// does not compile: a void function can't return a value
void broken()
{
    return 5;
}
```

A plain `return;` in the *middle* of a void function is legal and useful. It's an **early return** (lesson 8.12).

---

## 4. Parameters and Arguments (lesson 2.4)

### 4.1 Passing values in

| Term | Meaning | In the code below |
|---|---|---|
| **Parameter** | A variable in the function's header, filled in by the caller | `x`, `y` |
| **Argument** | The value given in the call | `4`, `5` |

```cpp
#include <iostream>

int add(int x, int y)           // each parameter needs its own type
{
    return x + y;
}

int multiply(int x, int y)
{
    return x * y;
}

int main()
{
    std::cout << add(4, 5) << '\n';                  // x = 4, y = 5
    std::cout << add(1 + 2, 3 * 4) << '\n';          // add(3, 12)
    std::cout << add(1, multiply(2, 3)) << '\n';     // add(1, 6)
    std::cout << add(1, add(2, 3)) << '\n';          // add(1, 5)

    int a { 5 };
    std::cout << add(a, a) << '\n';                  // add(5, 5)
    return 0;
}
```

```text
9
15
7
6
10
```

Arguments are matched to parameters **by position**. They can be any expression, and they're evaluated before the function's body runs.

### 4.2 Pass by value

Each parameter is a **new variable**, initialized with a **copy** of the argument. Changing it doesn't touch the original:

```cpp
#include <iostream>

void addOne(int x)
{
    x = x + 1;                  // changes the copy only
}

int main()
{
    int score { 10 };
    addOne(score);
    std::cout << score << '\n';
    return 0;
}
```

```text
10
```

To change the caller's variable you need a reference (lesson 12.5). To get a result out, return it.

### 4.3 Parameters and return values together

This pattern is the backbone of small programs: **get, compute, show.**

```cpp
// input: 21
#include <iostream>

int getValue()
{
    int input {};
    std::cin >> input;
    return input;
}

int doubleNumber(int x)
{
    return x * 2;
}

void printResult(int value)
{
    std::cout << "Result: " << value << '\n';
}

int main()
{
    int num { getValue() };
    printResult(doubleNumber(num));      // one function's result is another's argument
    return 0;
}
```

```text
Result: 42
```

### 4.4 Unnamed parameters

If a function has to accept a parameter it doesn't use, leave out the name to avoid a warning. A comment can record what it was:

```cpp
void onClick(int /*buttonId*/)
{
    std::cout << "clicked\n";
}
```

⚠️ **Don't write `void f()` as `void f(void)`.** It works, but it's a leftover from C.

---

## 5. Local Scope and Lifetime (lesson 2.5)

### 5.1 Two separate ideas

| | Lifetime | Scope |
|---|---|---|
| **Asks** | When does this **object exist**? | Where can this **name be used**? |
| **Belongs to** | runtime | compile-time |
| **For a local variable** | from its definition to the closing brace of its block | the same stretch of code |

**Local variables** are those defined inside a function body. Parameters count too.

They're **destroyed in reverse order of creation** at the closing brace. Using an object after it's destroyed is undefined behavior. Using a name outside its scope is a compile error, so for ordinary local variables the compiler protects you:

```cpp
// does not compile: total is out of scope in show()
#include <iostream>

void show()
{
    std::cout << total << '\n';
}

int main()
{
    int total { 5 };
    show();
    return 0;
}
```

**Two similar phrases:** an identifier is **out of scope** anywhere it can't be used. An object **goes out of scope** at the closing brace, when execution gets there.

### 5.2 Same name, different variable

```cpp
#include <iostream>

void doIt(int x)            // this x is doIt's own
{
    int y { 4 };
    x = 3;
    std::cout << "doIt: x = " << x << " y = " << y << '\n';
}

int main()
{
    int x { 1 };
    int y { 2 };
    doIt(x);
    std::cout << "main: x = " << x << " y = " << y << '\n';
    return 0;
}
```

```text
doIt: x = 3 y = 4
main: x = 1 y = 2
```

**You can name a function's variables without checking the rest of the program.** Functions communicate through parameters and return values only.

### 5.3 Where to define a local variable

**As close to its first use as is reasonable.** The reader sees the type and first value right where they matter, and there's less time for it to hold a wrong value. Old C code puts them all at the top because old compilers required it.

**Parameter or local variable?** If the caller supplies the starting value, make it a parameter. Otherwise a local.

### 5.4 Temporary objects

A returned value has to live somewhere until it's used. That unnamed object is a **temporary**. It has no scope, because it has no name, and it's destroyed at the end of the **full expression** that created it:

```cpp
int getValue() { return 7; }

void demo()
{
    std::cout << getValue() << '\n';   // temporary holds 7, prints, then is destroyed
}
```

---

## 6. Why Functions, and How to Use Them Well (lesson 2.6)

**What they give you:** organization, reuse, easier testing, easier extension, and **abstraction**: you can use a function by knowing its name, inputs, output and where it lives, without knowing how it works inside. You've been doing that with `std::cout` since Chapter 0.

**Four guidelines:**

1. Code that appears more than once should be a function.
2. Code with a clear set of inputs and outputs should be a function, especially if it's complicated.
3. **A function should do one task.** If you need "and" to describe it, consider splitting it.
4. When it gets too long or hard to follow, split it. That's **refactoring**.

**The usual mix-up is calculating and printing in the same function.** A `calculateArea` that prints can't be used in a bigger calculation. Have it return the value and let the caller print.

---

## 7. Forward Declarations and Definitions (lesson 2.7)

### 7.1 The problem

The compiler reads top to bottom. Call something it hasn't seen yet and it stops:

```cpp
// does not compile: add is used before the compiler has seen it
#include <iostream>

int main()
{
    std::cout << add(3, 4) << '\n';
    return 0;
}

int add(int x, int y)
{
    return x + y;
}
```

g++ says `'add' was not declared in this scope`. Visual Studio says `'add': identifier not found`.

### 7.2 Two fixes

**Reorder** the functions so each is defined before it's used. Fine for small programs, impossible when A calls B and B calls A.

**Or forward declare** it:

```cpp
#include <iostream>

int add(int x, int y);          // declaration: header plus a semicolon

int main()
{
    std::cout << add(3, 4) << '\n';
    return 0;
}

int add(int x, int y)           // definition
{
    return x + y;
}
```

```text
7
```

A function declaration (or **prototype**) has the return type, name and parameter types, then a semicolon. Parameter names are optional, `int add(int, int);`, but **keep them**: they document the call. The quickest way to write one is to copy the header and add `;`.

### 7.3 Declaration or definition?

| | Declaration | Definition |
|---|---|---|
| **Does** | Tells the compiler a name exists, and its type | Actually implements the function or creates the variable |
| **Satisfies** | the compiler | the compiler **and** the linker |
| **Example** | `int add(int x, int y);` | `int add(int x, int y) { return x + y; }` or `int x;` |
| **How many** | as many as you like | see the ODR below |

**Every definition is also a declaration.** One that isn't a definition is a **pure declaration**.

### 7.4 The one definition rule (ODR)

| Part | Rule | If you break it |
|---|---|---|
| 1 | Within a **file**, one definition per function, variable, type or template (in a given scope) | **compile** error |
| 2 | Within a **program**, one definition per function or variable (in a given scope) | **link** error |
| 3 | Types, templates, inline functions and inline variables may be defined in several files, **if every definition is identical** | **undefined behavior** |

### 7.5 Declared but never defined

```cpp
int add(int x, int y);     // a promise

int useAdd()
{
    return add(3, 4);      // the compiler is happy with this
}
```

This compiles. If nothing in the program ever defines `add`, **linking** fails with something like `undefined reference to 'add(int, int)'` or `unresolved external symbol`. If it's declared and never called, nobody complains.

---

## 8. Programs with Several Code Files (lesson 2.8)

### 8.1 The example

```cpp
// file: add.cpp
int add(int x, int y)
{
    return x + y;
}
```

```cpp
// file: main.cpp
#include <iostream>

int add(int x, int y);        // needed: main.cpp can't see add.cpp

int main()
{
    std::cout << add(3, 4) << '\n';
    return 0;
}
```

```text
7
```

Build both files together:

```
g++ -std=c++20 -Wall -Wextra main.cpp add.cpp -o app
```

**Why main.cpp needs the declaration even if add.cpp was compiled first:** the compiler handles each file on its own and then forgets it. That's deliberate. Files can be compiled in any order, changing one file means recompiling only that one, and names can't collide by accident across files.

**So every file includes what it uses.** If `add.cpp` printed something, it would need its own `#include <iostream>`.

### 8.2 Reading the error

| Error looks like | Stage | Cause | Fix |
|---|---|---|---|
| `'add' was not declared in this scope`, `identifier not found` | compiler | no declaration in this file | add the declaration, or include the header |
| `undefined reference to 'add(int, int)'`, `unresolved external symbol` | linker | no definition was built | add `add.cpp` to the project or command line |
| `multiple definition of 'add(int, int)'`, `already defined` | linker | defined in two files | keep one definition |

⚠️ **Never fix a linker error by writing `#include "add.cpp"`.** Compile the file instead.

⚠️ **In VS Code**, the default "run this file" button compiles only the open file. For more than one `.cpp`, use the command line, or the CMake setup in your [weekly builds](../Weekly%20Practice%20Builds/README.md).

---

## 9. Namespaces (lesson 2.9)

### 9.1 Naming collisions

Two things with the same name that can't be told apart are a **naming collision**. In one file it's a compile error, and across files a link error. The more code a program uses, the more likely it gets.

### 9.2 Namespaces separate names

A **namespace** is a region where names live apart from the same names elsewhere:

- Names outside every function, class and namespace are in the **global namespace**.
- Everything in the standard library is in the **`std` namespace**. That's why your own function called `cout` or `max` wouldn't break the library.
- A namespace holds only declarations and definitions, not loose statements to execute.

### 9.3 Getting at a name

**`::`** is the **scope resolution operator**. `std::cout` means "the `cout` in `std`", and a name written like that is a **qualified name**. **Use the prefix. It's the best practice.**

⚠️ **Avoid `using namespace std;`** at the top of a file, and never put it in a header. It makes every `std` name available unprefixed, so your names can collide with thousands you've never heard of:

```cpp
// does not compile: which cout?
#include <iostream>
using namespace std;

int cout() { return 5; }

int main()
{
    cout << "Hello\n";
    return 0;
}
```

It's also a trap for later: a future standard can add a name you already use. Many tutorials do it, but don't copy the habit.

---

## 10. The Preprocessor (lesson 2.10)

### 10.1 What it does

Before compiling, the **preprocessor** goes through each file and carries out the **directives**: lines that start with `#` and end at the newline, **with no semicolon**. The result is a **translation unit**, and that's what's compiled. Your file on disk isn't changed.

### 10.2 `#include`

Replaces the line with the full contents of the named file. That's all. Think of it as an automatic paste.

### 10.3 `#define`

Creates a **macro**: a rule for replacing text.

| Kind | Example | Advice |
|---|---|---|
| **Object-like, with text** | `#define MAX 30` | **Avoid.** Use a `constexpr` variable (lesson 5.6) |
| **Object-like, no text** | `#define DEBUG` | Fine: used with conditional compilation |
| **Function-like** | `#define SQUARE(x) ((x) * (x))` | **Avoid.** Use a function |

Macro names are in `ALL_CAPS` so nobody mistakes them for variables. *(Context: one reason to avoid them is that macros are pure text. They ignore scope and types, and they can rewrite code you didn't mean them to.)*

### 10.4 Conditional compilation

```cpp
#include <iostream>

#define PRINT_JOE                    // defined, with no text

int main()
{
#ifdef PRINT_JOE
    std::cout << "Joe\n";            // compiled
#endif

#ifdef PRINT_BOB
    std::cout << "Bob\n";            // removed: PRINT_BOB isn't defined
#endif

#ifndef PRINT_BOB
    std::cout << "no Bob\n";         // compiled
#endif

#if 0
    std::cout << "never compiled\n";  /* and this comment doesn't matter */
#endif

    return 0;
}
```

```text
Joe
no Bob
```

| Directive | Keeps the code if |
|---|---|
| `#ifdef X` | `X` is defined |
| `#ifndef X` | `X` is not defined |
| `#if 0` | never |

**`#if 0` is the best way to switch off a big block**, because unlike `/* */` it copes with comments inside. Change it to `#if 1` to turn the block back on.

### 10.5 Where a `#define` applies

**From its line to the end of that one file.** It ignores functions and braces, and other `.cpp` files don't see it. This matters for header guards in §12.

---

## 11. Header Files (lesson 2.11)

### 11.1 The idea

Typing the same declarations at the top of every file doesn't scale. Put them in a **header file** (`.h`) and `#include` it.

```cpp
// file: add.h
#ifndef ADD_H
#define ADD_H

int add(int x, int y);          // declaration only

#endif
```

```cpp
// file: add.cpp
#include "add.h"                // include your own paired header

int add(int x, int y)           // the one definition
{
    return x + y;
}
```

```cpp
// file: main.cpp
#include "add.h"                // brings in the declaration

#include <iostream>

int main()
{
    std::cout << add(3, 4) << '\n';
    return 0;
}
```

```text
7
```

**Headers aren't compiled on their own.** Only the `.cpp` files go on the command line.

### 11.2 Rules that prevent most trouble

**Put declarations in headers and definitions in `.cpp` files.** If `add.h` held the function's body, both `add.cpp` and `main.cpp` would receive a copy, and the linker would report multiple definitions. (Exceptions arrive later: inline functions, templates, types.)

**A `.cpp` file includes its own header.** Then the compiler can check that the two agree:

```cpp
// does not compile: the header said int
int something(int x);           // what the header declares

void something(int x)           // what the .cpp defines
{
}
```

Without the include, that mismatch gets much further before anyone notices.

**Don't `#include` `.cpp` files.**

### 11.3 Angle brackets or quotes?

| Form | For | Looks in |
|---|---|---|
| `#include "add.h"` | headers you wrote | the current file's folder first, then the include paths |
| `#include <iostream>` | the standard library and installed libraries | the include paths only |

**Use standard headers without `.h`**: `<iostream>`, not `<iostream.h>`. The old versions had `.h` and put names in the global namespace. For headers from C, prefer `<cmath>` to `<math.h>`. **Your own headers do use `.h`.**

For headers in other folders, set an include path in your build settings (`g++ -I./include`) and avoid writing `"../../stuff/thing.h"` in the code.

### 11.4 Include what you use

A header can include other headers, so you may get some for free. Those are **transitive includes**. **Don't rely on them.** Your program can compile today because `<iostream>` happens to include `<string>`, and fail on another compiler.

**Recommended order**, with a blank line between groups:

1. This file's paired header
2. Other headers from the same project
3. Third-party library headers
4. Standard library headers

This order makes a header that forgot one of its own includes fail straight away, because nothing before it covers for it. Within a group, go alphabetical.

### 11.5 Header checklist

- Has a header guard (§12)
- Holds declarations, not function or variable definitions
- Has the same base name as its `.cpp`
- Does one job
- Includes everything it needs to compile, and nothing else
- Comments on *what* each function does go here, and on *how* go in the `.cpp`

---

## 12. Header Guards (lesson 2.12)

### 12.1 The problem

`main.cpp` includes `square.h` and `wave.h`. `wave.h` includes `square.h` as well. Now `main.cpp` has the contents of `square.h` **twice**. If it contains any definition, that's a redefinition error, and nobody did anything wrong.

### 12.2 The solution

```cpp
#ifndef SQUARE_H        // 1. seen this before in this file? skip to #endif
#define SQUARE_H        // 2. no: remember that we have now

int getSquareSides();

#endif                  // 3. end of the guarded part
```

The first time, `SQUARE_H` isn't defined, so everything is kept. The second time it is, so the preprocessor drops the lot. **By convention the name is the file name in capitals with underscores.** It has to be unique across the project, so large projects add the folder or project name.

### 12.3 What a guard does not do

⚠️ **A guard stops repeats within one `.cpp` file. It doesn't stop the header going into several `.cpp` files.** `SQUARE_H` is forgotten at the end of each file (§10.5).

So a guard doesn't save you from putting a function definition in a header. Two `.cpp` files include it, each gets a copy, and the **linker** complains. The cure is still "definitions go in the `.cpp`".

### 12.4 `#pragma once`

One line at the top of the header that does the same job:

```cpp
#pragma once
```

| | `#ifndef` guard | `#pragma once` |
|---|---|---|
| **In the C++ standard** | yes | no, but every major compiler supports it |
| **Can clash with another guard** | yes, if names repeat | no |
| **Copies of a file in two folders** | handled | can fail |

LearnCpp suggests traditional guards for maximum portability. Your weekly builds use them too. Either is fine. **Pick one and put it in every header**, even headers that only have declarations.

---

## 13. How to Design Your First Programs (lesson 2.13)

**Design, before typing code:**

1. **State the goal** in a sentence or two, from the user's side: "Let the user convert a temperature."
2. **List the requirements**: what it must do, and limits it must respect. *What*, not *how*.
3. **Pick tools, and set up a backup.** At this stage: your editor and git.
4. **Break the problem down.** Either top-down (split the big task until each piece is easy) or bottom-up (list the small tasks, then group them).
5. **Work out the order** the pieces run in.

**Then implement:**

1. **Outline `main`** with the steps as comments or calls.
2. **Write one function at a time.** Write, compile, test, move on. Remove test code when you're done with it.
3. **Test the whole program.**

An outline for the Week 1 build might start like this:

```cpp
int main()
{
    // 1. show the menu
    // 2. read the choice
    // 3. read the value
    // 4. convert it
    // 5. print the result
    return 0;
}
```

A **stub** is an empty or hard-coded function that lets the rest compile until you write the real one. The [weekly builds](../Weekly%20Practice%20Builds/README.md) are full of them.

**Advice from the lesson worth keeping:** start simple, add features over time, focus on one area at a time, test as you go, don't perfect early code, and value maintainability over speed.

---

## 14. Common Mistakes

| Mistake | What you see | Fix |
|---|---|---|
| Calling `f;` instead of `f();` | nothing happens | add the parentheses |
| Calling an input function twice to use its value twice | the user is asked twice | store the result |
| A path with no `return` | odd values, or a warning | return on every path |
| Expecting a function to change its argument | the original is unchanged | return the new value |
| `int add(int x, y)` | compile error | each parameter needs a type |
| Using a function above its definition | "not declared in this scope" | forward declare it |
| `.cpp` file not in the build | "undefined reference" | add it to the command or project |
| Function body in a header | "multiple definition" | body in the `.cpp`, declaration in the `.h` |
| `#include "add.cpp"` | works, then "multiple definition" | compile it separately |
| `#define X 5;` | strange errors where `X` is used | no semicolon, or better, no macro |
| Semicolon after a function's header: `int f(); {` | "expected unqualified-id" | no `;` in a definition |
| Two headers with the same guard name | one is silently skipped | make guard names unique |

---

## 15. Key Takeaways

- A function call pauses the caller, runs the callee, and comes back.
- `return` sends back a **copy** of one value and ends the function. A non-void function must return on every path.
- **Parameters** are the function's own variables, filled with copies of the **arguments**.
- **Scope** is where a name can be used. **Lifetime** is when the object exists.
- Define variables near their first use.
- One function, one task. Don't repeat yourself.
- The compiler reads top to bottom and one file at a time, so everything needs a **declaration** before it's used.
- A **definition** implements it. The **ODR** allows one per program for normal functions and variables.
- **Compiler error about a name:** missing declaration. **Linker error:** missing or duplicate definition.
- `#include` pastes a file. Declarations go in headers, definitions in `.cpp` files, and each `.cpp` includes its own header.
- Header guards stop double inclusion **within one file** only.
- Write `std::`. Avoid `using namespace std;`.
- Include every header you use, directly.

---

## 16. Glossary

| Term | Definition |
|---|---|
| **Argument** | A value passed to a function in a call |
| **Callee / caller** | The function being called / the one calling it |
| **Conditional compilation** | Including or removing code with `#ifdef`, `#ifndef`, `#if` |
| **Declaration** | Tells the compiler a name exists and what type it has |
| **Definition** | Implements a function or creates a variable |
| **DRY** | Don't Repeat Yourself |
| **Early return** | A `return` before the end of a function |
| **Forward declaration** | A declaration placed before the definition so the name can be used |
| **Function prototype** | A function declaration: return type, name, parameter types, `;` |
| **Global namespace** | Where names go when they aren't in anything else |
| **Header file** | A `.h` file of declarations meant to be included |
| **Header guard** | `#ifndef`/`#define`/`#endif` around a header to stop repeats |
| **Lifetime** | The time between an object's creation and destruction |
| **Linker** | The tool that combines compiled files and connects uses to definitions |
| **Local variable** | A variable defined inside a function |
| **Macro** | A text-replacement rule made with `#define` |
| **Namespace** | A region that keeps its names separate from others |
| **Naming collision** | Two identical names that can't be told apart |
| **ODR** | The one definition rule |
| **Parameter** | A variable in a function's header |
| **Pass by value** | Copying the argument into the parameter |
| **Preprocessor** | The step that handles `#` directives before compiling |
| **Qualified name** | A name with its scope, like `std::cout` |
| **Refactoring** | Restructuring code without changing what it does |
| **Scope** | Where in the source a name can be used |
| **Scope resolution operator** | `::` |
| **Status code** | The value `main` returns |
| **Temporary object** | An unnamed object that lasts until the end of the full expression |
| **Transitive include** | A header you got only because another header included it |
| **Translation unit** | One `.cpp` file after preprocessing |

---

## 17. Questions to Test Your Understanding

1. What does this print?

   ```cpp
   #include <iostream>

   int mystery(int x)
   {
       x = x + 1;
       return x * 2;
   }

   int main()
   {
       int x { 3 };
       std::cout << mystery(x) << ' ' << x << '\n';
       return 0;
   }
   ```

   <details>
   <summary>Answer</summary>

   **`8 3`**. `mystery`'s `x` is a copy. It becomes 4, and `4 * 2` is returned. `main`'s `x` is never touched.

   </details>

2. Find every problem: `void multiply(int x, y) { return x * y }`

   <details>
   <summary>Answer</summary>

   - `y` has no type: it must be `int y`.
   - A `void` function can't return a value: the return type should be `int`.
   - The semicolon after `x * y` is missing.

   Corrected: `int multiply(int x, int y) { return x * y; }`

   </details>

3. What's the difference between scope and lifetime? Which one is a compile-time idea?

   <details>
   <summary>Answer</summary>

   **Scope** is the part of the source code where a name can be used, and it's a **compile-time** property. **Lifetime** is the period while the program runs in which the object exists, a **runtime** property. For ordinary local variables they cover the same stretch of code, which is why they're easy to confuse.

   </details>

4. For each program, does it fail to compile, fail to link, or work? (a) `add` is called in `main` and defined below it, with no declaration. (b) `add` is declared above `main`, called in `main`, and defined nowhere. (c) `add` is declared above `main`, defined nowhere, and never called.

   <details>
   <summary>Answer</summary>

   - (a) **Fails to compile**: the compiler hasn't seen `add` when it meets the call.
   - (b) **Compiles, fails to link**: the declaration satisfies the compiler, and the linker can't find a definition.
   - (c) **Works**: nothing ever needs the definition.

   </details>

5. You get `undefined reference to 'getChoice()'` building the Week 1 project with `g++ main.cpp`. What happened, and what's the fix?

   <details>
   <summary>Answer</summary>

   It's a **linker** error. `main.cpp` included `io.h`, so the compiler knew the declaration, but `io.cpp`, which has the definition, wasn't compiled. Build all the files: `g++ -std=c++20 -Wall -Wextra *.cpp -o app`.

   </details>

6. `math.h` in your project has a proper header guard and contains `int square(int x) { return x * x; }`. `a.cpp` and `b.cpp` both include it. What happens, and why doesn't the guard help?

   <details>
   <summary>Answer</summary>

   Both files compile, and then the **linker** reports a multiple definition of `square`. A guard only stops the header being pasted twice into **the same** `.cpp`. The guard's macro is gone when the compiler starts the next file, so each gets one copy. Move the body to a `.cpp` and leave `int square(int x);` in the header. (Also, pick another name. `math.h` is a real C header.)

   </details>

7. Why should `io.cpp` include `io.h` when it would often compile without it?

   <details>
   <summary>Answer</summary>

   The compiler then sees the declaration and the definition together and reports a mismatch, such as a different return type, as a **compile** error. Without it, the mismatch shows up later, at link time or not at all. It also brings in any types the header defines.

   </details>

8. What's in the preprocessor's output for this code?

   ```cpp
   #define LIMIT 10
   int main()
   {
   #ifdef LIMIT
       int x { LIMIT };
   #else
       int x { 0 };
   #endif
       return x;
   }
   ```

   <details>
   <summary>Answer</summary>

   No directives, and only the branch that was kept:

   ```cpp
   int main()
   {
       int x { 10 };
       return x;
   }
   ```

   In `#ifdef LIMIT` the name isn't replaced by `10`, because macros aren't substituted in `#ifdef`. In `{ LIMIT }` it is.

   </details>

9. Put these includes for `game.cpp` in the recommended order: `<iostream>`, `"input.h"`, `<string>`, `"game.h"`. Why that order?

   <details>
   <summary>Answer</summary>

   ```
   #include "game.h"

   #include "input.h"

   #include <iostream>
   #include <string>
   ```

   Paired header, then project headers, then the standard library. If `game.h` forgot an include it needs, it fails right here. With `<string>` first, the mistake would be hidden until some other file included `game.h` alone.

   </details>

10. A friend's `calculateTax` function reads the price from `std::cin`, computes the tax and prints it. How would you restructure it, and what do you gain?

    <details>
    <summary>Answer</summary>

    Split it into three: one that reads the price and returns it, `double calculateTax(double price)` that only computes and returns, and one that prints. Each has a single task. `calculateTax` can then be tested with known values, reused in a bigger calculation, and used in a program where the price comes from a file.

    </details>

11. What are two things wrong with `using namespace std;` in a header file?

    <details>
    <summary>Answer</summary>

    It makes every `std` name available without a prefix, so names in your code can **collide** with library names, including ones added in later standards. And in a header it's **forced on every file that includes it**, whose authors didn't choose it and may not know.

    </details>

12. What does this print, and in what order are the variables destroyed?

    ```cpp
    #include <iostream>

    int add(int x, int y)
    {
        int z { x + y };
        return z;
    }

    int main()
    {
        int a { add(2, 3) };
        int b { add(a, a) };
        std::cout << b << '\n';
        return 0;
    }
    ```

    <details>
    <summary>Answer</summary>

    **`10`**. In each call to `add`, `z` is destroyed first, then `y` and `x` (reverse order of creation). That happens twice, once per call. At the end of `main`, `b` is destroyed, then `a`.

    </details>

---

## 18. Practice Ideas for Your Own Files

1. Rewrite a Chapter 1 program as get, compute, show: three functions and a `main` of three or four lines.
2. The chapter quiz in your own words: `readNumber()` and `writeAnswer(int)` in one file, then moved to `io.cpp` with forward declarations, then with `io.h`. Do all three stages. The point is seeing what each one fixes.
3. **Cause each error on purpose and write down the message:** remove a declaration, leave a `.cpp` off the command line, put a function body in a header used by two files, delete a header guard from a header that defines something.
4. Run `g++ -E main.cpp` on a file that includes only your own header, and read what the preprocessor made.

---

## 19. Where This Goes Next

- **[Chapter 1](../Chapter%201/Chapter%201%20-%20C++%20Basics%20-%20Study%20Guide.md)**: initialization (§4) is what happens to each parameter in a call.
- **[Chapter 3](../Chapter%203/Chapter%203%20-%20Debugging%20C++%20Programs%20-%20Study%20Guide.md)**: the call stack shows this chapter's calls and returns happening.
- **[Chapter 7](../Chapter%207/Chapter%207%20-%20Scope,%20Duration,%20and%20Linkage%20-%20Study%20Guide.md)**: your own namespaces, global variables, inline functions, and the full story on scope.
- **[Chapter 11](../Chapter%2011/Chapter%2011%20-%20Function%20Overloading%20and%20Function%20Templates%20-%20Study%20Guide.md)**: several functions with one name, and why templates do go in headers.
- **[Chapter 12](../Chapter%2012/Chapter%2012%20-%20References%20and%20Pointers%20-%20Study%20Guide.md)**: how a function *can* change its caller's variables.
- **[Week 1 build](../Weekly%20Practice%20Builds/week1_unit_converter/main.cpp)**: three header and source pairs plus `main.cpp`. This chapter's file layout, ready to fill in.

---

*End of Chapter 2. Functions take copies in and send one copy back, and their variables are nobody else's business. Files are compiled one at a time, so each needs declarations for whatever it uses, and the linker needs exactly one definition of each. Headers carry the declarations, `.cpp` files hold the definitions, and guards stop a header landing twice in the same file. When a build fails, first ask whether the compiler or the linker is talking.*
