# LearnCpp: Modern C++
## Chapter 1 — C++ Basics
**Source:** [learncpp.com, Chapter 1](https://www.learncpp.com/#Chapter1), lessons 1.1 to 1.11 and the chapter quiz
**In the plan:** Monday, December 28 (with Chapter 0), Week 1 ([Learning Plan](../Learning%20Plan.md))

---

**This chapter is the vocabulary for everything after it.** It takes the Hello World program from Chapter 0 and names each part, then adds just enough to write a program that reads a number, does arithmetic and prints a result. It moves in four steps:

| § | Step | Lessons |
|---|---|---|
| **§1–§2** | **What a program is made of**: statements, functions, `main`, comments | 1.1–1.2 |
| **§3–§4** | **Storing data**: objects, variables, types, assignment and initialization | 1.3–1.4 |
| **§5–§6** | **Input and output**, and what goes wrong when a variable has no value | 1.5–1.6 |
| **§7–§11** | **Writing it well**: names, layout, operators, expressions, and how to build a program in small steps | 1.7–1.11 |

**If you only learn three things here**, make them these:

1. **Initialize every variable, with braces**: `int x { 5 };` or `int x {};` (§4).
2. **Reading an uninitialized variable is undefined behavior.** The program may print garbage, crash, or look fine (§6).
3. **`std::cin >> x` reads as much as fits and leaves the rest in the buffer** (§5.4). Most beginner input bugs come from this.

**About this guide.** It is written in its own words from the lessons, with its own examples. Every program here was compiled with g++ 13.2 (`-std=c++20 -Wall -Wextra`) and the outputs shown are real. Points that go beyond the lessons are marked *(context)*.

---

## 1. Statements and the Structure of a Program (lesson 1.1)

### 1.1 The words

| Term | Meaning |
|---|---|
| **Statement** | An instruction that makes the program perform some action. The smallest complete unit of a program. Most end in `;` |
| **Function** | A named group of statements that run in order, top to bottom |
| **`main`** | The function every program must have. Execution starts at its first statement |
| **Function body** | Everything between a function's `{` and `}` |
| **Identifier** | The name of a function, variable, type and so on |
| **Syntax** | The grammar rules of the language |
| **Library** | Precompiled code packaged up for reuse |
| **C++ standard library** | The library that ships with C++. `iostream` is the part for input and output |

### 1.2 Hello World, line by line

```cpp
#include <iostream>              // 1

int main()                       // 2
{                                // 3
    std::cout << "Hello!\n";     // 4
    return 0;                    // 5
}                                // 6
```

```text
Hello!
```

1. A **preprocessor directive**, not a statement, so no semicolon. It brings in the contents of the `iostream` header. Without it the compiler doesn't know what `std::cout` is.
2. Declares the function `main`, which returns an `int`.
3. Start of the function body.
4. Sends text to the console.
5. The **return statement**. It hands `0` back to the operating system, which means "ran normally".
6. End of the body, and here the end of the program.

### 1.3 Syntax errors

Break a grammar rule and the compiler stops with a **syntax error**. The classic one is a missing semicolon:

```cpp
// does not compile
#include <iostream>
int main()
{
    std::cout << "Hello!\n"
    return 0;
}
```

g++ reports `expected ';' before 'return'`.

⚠️ **The reported line isn't always the line to fix.** The compiler only notices the missing `;` when it meets something that can't follow. Some compilers point at the `return` line. **If the reported line looks fine, check the one above it.**

**Fix the first error first** *(context)*. One missing symbol can produce a dozen follow-on errors that vanish once it's fixed.

---

## 2. Comments (lesson 1.2)

### 2.1 The two kinds

| Kind | Looks like | Ends at |
|---|---|---|
| **Single-line** | `// text` | the end of the line |
| **Multi-line** | `/* text */` | the first `*/` |

⚠️ **Multi-line comments don't nest.** The first `*/` ends the comment, whatever you meant:

```cpp
// does not compile
/* outer /* inner */ this text is now code */
```

Single-line comments inside a multi-line one are fine.

### 2.2 What to write: what, how, why

| Where | Say | Example |
|---|---|---|
| Top of a program, library or function | **What** it does | `// Converts a temperature between Celsius and Fahrenheit` |
| Inside a function, above a block | **How** it does it | `// Weight each score, add them up, divide by the total weight` |
| On a single statement | **Why** it's there | `// Pairs only, so double the quantity` |

**The test for a statement comment:** does it tell you something the code doesn't?

```cpp
int quantity { 3 };
int price { 4 };

// Bad: repeats the code
// Multiply quantity by 2 by price
int cost { quantity * 2 * price };

// Good: explains the 2
// These are sold in pairs, so the real count is double
int betterCost { quantity * 2 * price };
```

If a statement needs a comment to explain *what* it does, the statement probably needs rewriting.

### 2.3 Commenting out code

Turning code into a comment switches it off without deleting it. Good uses:

- Part of the program doesn't compile yet and you need the rest to run.
- You're hunting for the line that causes a bug (Chapter 3 builds on this).
- You want to try a replacement and keep the original nearby.

**Tip:** use `//` for all normal comments. Then `/* */` is always free for switching off a block, with no nesting problem. In VS Code, **Ctrl+/** toggles comments on the selected lines.

---

## 3. Objects and Variables (lesson 1.3)

### 3.1 From memory to a variable

| Term | Meaning |
|---|---|
| **Data** | Information a computer can move, process or store |
| **Value** | A single piece of data: `5`, `'a'`, `"Hello"` |
| **RAM** | The main memory a running program uses |
| **Object** | A region of storage that can hold a value |
| **Variable** | An object that has a **name** |

**C++ doesn't encourage working with memory addresses directly.** You ask for an object, the compiler and operating system decide where it lives, and you use its name.

**Quotes tell the compiler what kind of value it is:**

- `5` is a number
- `'5'` is a single **character**
- `"5"` is **text**

### 3.2 Defining a variable

```cpp
int x;          // defines a variable named x, of type int
double width;   // defines a variable named width, of type double
```

A **definition** gives the compiler a name and a type. Two different things happen at two different times:

| When | What happens |
|---|---|
| **Compile-time** | The compiler notes that `x` exists and is an `int`, so it knows how much memory it needs and which operations make sense |
| **Runtime** | Storage is reserved for it. This is **allocation**, and it's when the object is **created** |

**The type must be known at compile-time**, and a variable's type never changes afterwards.

### 3.3 Several variables at once

```cpp
int a, b;       // legal: two ints
```

```cpp
// does not compile: the type is only written once
int a, int b;
```

You also can't mix types in one statement. **Best practice: one variable per line.** It's easier to read, easier to comment, and avoids the trap in §4.5.

---

## 4. Assignment and Initialization (lesson 1.4)

### 4.1 The difference

| | Assignment | Initialization |
|---|---|---|
| **When** | Any time after the variable exists | At the moment it's created |
| **How often** | As many times as you like | Exactly once |
| **Looks like** | `x = 5;` | `int x { 5 };` |
| **What it does** | Replaces the current value | Gives the first value |

```cpp
#include <iostream>

int main()
{
    int width { 5 };              // initialization
    std::cout << width << '\n';

    width = 7;                    // assignment: the 5 is gone
    std::cout << width << '\n';

    return 0;
}
```

```text
5
7
```

A normal variable holds **one value at a time**. By default, `=` **copies** the right-hand value into the left-hand variable (**copy-assignment**).

⚠️ **`=` is not `==`.** `=` assigns. `==` tests whether two values are equal (Chapter 4).

### 4.2 The five forms

| Form | Code | Name |
|---|---|---|
| No initializer | `int a;` | **Default-initialization** |
| Equals sign | `int b = 5;` | **Copy-initialization** |
| Parentheses | `int c ( 6 );` | **Direct-initialization** |
| Braces | `int d { 7 };` | **Direct-list-initialization** ← preferred |
| Empty braces | `int e {};` | **Value-initialization** ← preferred |

Your own [Initialization.cpp](Initialization.cpp) has all five. Notes on each:

- **Default-initialization** usually does *nothing* for an `int`: the variable holds whatever was in that memory. See §6.
- **Copy-initialization** came from C. It fell out of favor because it could be slower for complex types. C++17 fixed most of that, so you'll still see it often.
- **Direct-initialization** fixed some problems of copy-initialization, but parentheses are hard to tell apart from function declarations.
- **List-initialization** (C++11) works in nearly every situation, which is why it's also called *uniform* initialization. `int d = { 7 };` is a rarer version called copy-list-initialization.
- **Value-initialization** sets an `int` or `double` to **zero**.

### 4.3 Why braces win: narrowing conversions

An `int` can't hold `4.5`. The older forms silently drop the fraction. Braces refuse:

```cpp
int w2 = 4.5;     // compiles: w2 is 4
int w3 ( 4.5 );   // compiles: w3 is 4
```

```cpp
// does not compile: narrowing conversion from double to int
int w1 { 4.5 };
```

**The error is the feature.** Losing data silently is a bug you find weeks later. A compile error is one you find now.

*(This is why your `Initialization.cpp` doesn't compile as it stands. The `w1` line is meant to fail. Comment it out to run the rest.)*

⚠️ **g++ gives an error only when the value is a constant like `4.5`.** For a variable, as in `int w4 { someDouble };`, it gives a warning and compiles. Read your warnings. ([Chapter 10 §4.2](../Chapter%2010/Chapter%2010%20-%20Type%20Conversion,%20Aliases,%20and%20Deduction%20-%20Study%20Guide.md) shows how to make it an error every time.)

**This applies to initialization only.** Later on, `width = 4.5;` is an assignment, so it still drops the fraction.

### 4.4 `{ 0 }` or `{}`?

Both give zero. The difference is what you tell the reader:

```cpp
int count { 0 };   // the 0 matters: we start counting from it
int input {};      // placeholder: about to be replaced
```

- Use **`{ 0 }`** when the program really uses that zero.
- Use **`{}`** when the value is temporary, such as just before `std::cin`.

### 4.5 The multiple-variable trap

```cpp
int a, b = 5;       // a is NOT 5. Only b is initialized
int c { 5 }, d { 5 };  // both initialized
```

**Each variable needs its own initializer.** Another reason to keep to one per line.

### 4.6 Unused variables and `[[maybe_unused]]`

With warnings on, the compiler complains about a variable you initialize and never use. Usually it's right: delete it, or use it. When you want to keep it (a list of constants, say), C++17 lets you mark it:

```cpp
#include <iostream>

int main()
{
    [[maybe_unused]] double pi { 3.14159 };
    [[maybe_unused]] double gravity { 9.8 };   // never used, no warning

    std::cout << pi << '\n';
    return 0;
}
```

```text
3.14159
```

**Instantiation** is the word for "created and initialized". You'll meet it again with templates (Chapter 11) and classes (Chapter 14).

---

## 5. Input and Output: `cout`, `cin`, `endl` (lesson 1.5)

### 5.1 Output

```cpp
#include <iostream>

int main()
{
    int x { 5 };
    std::cout << "x is " << x << '\n';     // chain as many << as you like
    std::cout << "twice x is " << x * 2 << '\n';
    return 0;
}
```

```text
x is 5
twice x is 10
```

- **`std::cout`** stands for "character output".
- **`<<`** is the **insertion operator**. Data moves the way the arrows point: into `cout`.
- **Nothing adds a line break for you.** Two statements without a newline print on the same line.

### 5.2 `'\n'` or `std::endl`?

`cout` is **buffered**: output is collected in memory and sent to the screen in batches, because each transfer is slow. Sending the batch is called **flushing**.

| | New line? | Flushes? |
|---|---|---|
| `'\n'` | yes | no |
| `std::endl` | yes | **yes**, every time |

**Prefer `'\n'`.** `cout` flushes itself often enough, and flushing after every line slows a program that prints a lot.

⚠️ **It's a backslash.** `'/n'` isn't a newline. It's a multi-character literal, and it prints as a strange number such as `12142`.

**Quotes:** `'\n'` alone takes single quotes because it's one character. Inside longer text use double quotes: `"Done.\n"`. Never write `'.\n'`.

### 5.3 Input

```cpp
// input: 4 7
#include <iostream>

int main()
{
    std::cout << "Enter two numbers: ";

    int a {};
    int b {};
    std::cin >> a >> b;            // reads two values, separated by whitespace

    std::cout << "Sum: " << a + b << '\n';
    return 0;
}
```

With the input `4 7`, it prints `Enter two numbers: Sum: 11` (in a real console your typing and Enter appear in between).

- **`std::cin`** stands for "character input". **`>>`** is the **extraction operator**, and it points from `cin` into the variable.
- `>>` needs a **variable** on the right: somewhere to put the value.
- You don't need to print `'\n'` after a prompt. The user's Enter key moves the cursor down.
- Initialize the variable first anyway, with `{}`.

### 5.4 How extraction works

`std::cin` is buffered too. What the user types, **including the `'\n'` from Enter**, waits in a queue (first in, first out). For `std::cin >> x`:

1. If an earlier extraction failed and wasn't cleared, stop here.
2. **Skip leading whitespace** (spaces, tabs, newlines).
3. If the buffer is empty now, **wait** for the user to type a line.
4. **Take characters as long as they fit the type**, and stop at the first one that doesn't.
5. If at least one character was taken: success, and the value goes into `x`. If none: **failure**, and `x` becomes **0** (since C++11). Every later extraction fails too, until the stream is cleared (lesson 9.5).

**Whatever isn't taken stays in the buffer for the next `>>`.** For `int x {}; std::cin >> x;`:

| Typed | `x` | Left in the buffer | Why |
|---|---|---|---|
| `5` | 5 | newline | |
| `   +5` | 5 | newline | whitespace is skipped, a leading `+` is allowed |
| `-3` | -3 | newline | a leading `-` is allowed |
| `3.9` | 3 | `.9` | `.` can't be part of an int. **Not rounded**, just stopped |
| `123abc` | 123 | `abc` | stops at `a` |
| `5b6` | 5 | `b6` | stops at `b` |
| `Hello` | 0 | `Hello` | nothing fits: failure |
| `3000000000` | 2147483647 | newline | too big for an int: clamped to the largest value, and counts as **failure** |

**See the leftover cause trouble:**

```cpp
// input: 3.9
#include <iostream>

int main()
{
    int a {};
    int b {};
    std::cin >> a;      // takes 3, leaves .9
    std::cin >> b;      // meets '.', fails at once, doesn't wait for the user
    std::cout << a << ' ' << b << '\n';
    return 0;
}
```

```text
3 0
```

This is why some programs seem to "skip" a question. Lesson 9.5 shows how to handle it, and the [Week 2 guessing game](../Weekly%20Practice%20Builds/week2_guessing_game/main.cpp) needs it.

---

## 6. Uninitialized Variables and Undefined Behavior (lesson 1.6)

### 6.1 Uninitialized

```cpp
// undefined behavior: x never got a value
#include <iostream>

int main()
{
    int x;
    std::cout << x << '\n';
    return 0;
}
```

`x` holds an **indeterminate value**: whatever bits the memory already had. It could print `0` today and `-858993460` tomorrow.

**Three words that sound alike:**

| Word | Meaning |
|---|---|
| **Initialized** | Given a value at the point of definition |
| **Assigned** | Given a value after definition |
| **Uninitialized** | Not given a known value by either |

**Why does C++ allow this?** Speed, inherited from C. Filling 100,000 variables with zeros is wasted work if you're about to overwrite them. On a modern machine the cost is tiny, so initialize.

⚠️ **Debug builds can hide the bug.** Some compilers fill memory with a fixed pattern in debug mode only. The program looks steady while you develop and misbehaves in release.

### 6.2 Undefined behavior (UB)

**Undefined behavior is what you get when code does something the language gives no rules for.** Possible results:

- a different answer each run
- the same wrong answer every run
- a correct answer some of the time
- a crash, now or later
- **a program that seems to work**, until you change the compiler, a setting or an unrelated line

**"It works on my machine" proves nothing about UB.** The last symptom is the dangerous one.

### 6.3 Two milder cousins

| | Who decides | Documented? | Example |
|---|---|---|---|
| **Undefined** | nobody | no | reading an uninitialized `int` |
| **Implementation-defined** | your compiler | **yes** | the size of an `int` (usually 4 bytes, sometimes 2) |
| **Unspecified** | your compiler | no | the order function arguments are evaluated in (lesson 6.1) |

Avoid relying on the last two where you can: code that does isn't portable.

---

## 7. Keywords and Names (lesson 1.7)

### 7.1 Keywords

C++23 reserves **92 words**, such as `int`, `return`, `if` and `class`. You can't use them as names. `override`, `final`, `import` and `module` are special only in certain places.

You don't need to memorize the list. Your editor colors them.

### 7.2 The rules (the compiler enforces these)

1. Not a keyword.
2. Only letters, digits and underscores.
3. Doesn't start with a digit.
4. **Case-sensitive**: `total`, `Total` and `TOTAL` are three different names.

### 7.3 The conventions (people expect these)

| Do | Don't | Why |
|---|---|---|
| `value` | `Value`, `VALUE` | variables and functions start lowercase. Uppercase starts suggest your own types |
| `userScore` or `user_score` | `userscore` | pick one multi-word style and keep it |
| `count` | `_count` | a leading underscore is commonly reserved for the compiler and library |
| `customerCount` | `c`, `cstmrCnt` | abbreviations save seconds and cost every reader |
| `numChars` | `data` | say what it holds |

**How long should a name be?** Match it to how widely it's used. `i` is fine in a three-line loop. A name used across a whole file should describe itself. If something is obvious, keep it short; if it's specific, spell it out.

**In an existing project, follow the project's style**, even when it isn't modern best practice.

---

## 8. Whitespace and Layout (lesson 1.8)

**C++ is whitespace-independent, mostly.** The compiler ignores extra spaces, tabs and newlines, except where:

- two words need a separator (`int x`, not `intx`)
- a `//` comment ends at the newline
- `#include` lines must each be on their own line
- **text inside quotes** is kept exactly

```cpp
#include <iostream>

int main()
{
    std::cout << "one     two\n";      // spaces inside quotes are kept
    std::cout << "split "
                 "text\n";             // neighboring strings are joined
    return 0;
}
```

```text
one     two
split text
```

A quoted string can't run over a line break in the source.

**Layout habits:**

- Indent one level (4 spaces) inside each pair of braces.
- Put braces on their own lines, or keep the opening one on the function's line. Be consistent.
- Keep lines to about **80 characters**.
- When you split a long line, start the new one with the operator, so it's clear the line continues:

```cpp
int total { 100 + 200 + 300
          + 400 + 500 };
```

- Use blank lines to separate steps.

**Let the editor do it.** In VS Code: **Shift+Alt+F** formats the file.

---

## 9. Literals and Operators (lesson 1.9)

### 9.1 Literals

A **literal** is a fixed value written straight into the code: `5`, `3.14`, `"Hello"`. Its value can't change. A variable names a storage location whose value can.

### 9.2 Operators

An **operator** takes inputs (**operands**) and produces an output (its **return value**). In `2 + 3`, the operands are `2` and `3`, the operator is `+`, and the return value is `5`.

**Arity** is how many operands an operator takes:

| Arity | Operands | Example |
|---|---|---|
| **Unary** | 1 | `-5` |
| **Binary** | 2 | `3 + 4`, `x = 5`, `std::cout << x` |
| **Ternary** | 3 | the conditional operator `?:` (lesson 6.6), the only one |
| **Nullary** | 0 | `throw` (Chapter 27) |

The same symbol can have two forms: `-` is unary in `-x` and binary in `a - x`.

**Order** follows ordinary math: parentheses, then exponents, then `*` and `/`, then `+` and `-`. Same-level operators go left to right. (C++ has no exponent operator, see lesson 6.3.)

### 9.3 Return values and side effects

A **side effect** is anything an operator or function does beyond producing its return value.

| Expression | Return value | Side effect |
|---|---|---|
| `2 + 3` | 5 | none |
| `x = 5` | `x` | `x` now holds 5 |
| `std::cout << x` | `std::cout` | prints |

**That last column explains two things you've already used:**

```cpp
#include <iostream>

int main()
{
    int x {};
    int y {};

    x = y = 5;                      // x = (y = 5): y = 5 returns y, then x gets it
    std::cout << x << ' ' << y << '\n';   // each << returns cout, ready for the next <<
    return 0;
}
```

```text
5 5
```

---

## 10. Expressions (lesson 1.10)

### 10.1 What one is

An **expression** is a combination of literals, variables, operators and function calls that can be **evaluated** to a result. `2 + 3`, `x`, `x * 2` and `"Hello"` are all expressions.

**The useful rule:** wherever C++ wants a value, you can put any expression that produces one.

```cpp
int x { 2 + 3 };      // instead of int x { 5 };
int y { x * x - 1 };  // 24
```

### 10.2 Expression or statement?

| | Expression | Statement |
|---|---|---|
| **Purpose** | calculate a value | perform an action |
| **Ends in `;`** | no | usually |
| **Can stand alone** | no, it has to be part of a statement | yes |

Add a semicolon to an expression and you get an **expression statement**: it's evaluated, and its result is thrown away. That's useful when there's a side effect (`x = 5;`) and pointless when there isn't:

```cpp
int x { 3 };
x = 5;      // useful: x changes
2 * 3;      // useless: computes 6, discards it (many compilers warn)
```

### 10.3 Parts of an expression

For `x = 4 + 5`:

- **Subexpressions** are the ones used as operands: `x`, `4 + 5`, and inside that `4` and `5`.
- The **full expression** is the whole thing: `x = 4 + 5`.
- It's a **compound expression** because it uses two or more operators.

---

## 11. Developing Your First Program (lesson 1.11)

**The task:** read a number, print its double. The lesson uses it to show two skills.

### 11.1 Work in small steps

Write the empty `main`. Compile. Add the prompt. Compile. Add the input. Compile. Add the output. Compile.

**When something breaks, the cause is in what you just added.** Write fifty lines first and it could be anywhere.

### 11.2 Three solutions, one good

```cpp
int num {};
std::cin >> num;

// 1. Overwrites the input
num = num * 2;                       // the user's number is gone, and "num" now lies
std::cout << num << '\n';
```

```cpp
int num {};
std::cin >> num;

// 2. Extra variable: fine, but only used once
int doubled { num * 2 };
std::cout << doubled << '\n';
```

```cpp
// input: 4
#include <iostream>

int main()
{
    std::cout << "Enter an integer: ";
    int num {};
    std::cin >> num;

    // 3. Preferred: print the expression directly
    std::cout << "Double that number is: " << num * 2 << '\n';
    return 0;
}
```

**Why 3 is better than 1:** one variable, one meaning. `num` is still what the user typed, so the program can grow (print the triple as well, say) without surprises.

**Solution 2 becomes the right one** when the result is needed twice or the expression is hard to read.

**Your first version doesn't have to be good.** Get it working, then clean it up.

---

## 12. Common Mistakes

| Mistake | What you see | Fix |
|---|---|---|
| Missing `;` | error on that line **or the next** | add it, check the line above |
| Missing `#include <iostream>` | `'cout' is not a member of 'std'` | include it |
| `int x;` and then reading `x` | random values, or fine until it isn't | `int x {};` |
| `int a, b = 5;` | `a` is uninitialized | one variable per line |
| `int x { 4.5 };` | narrowing error | use `double`, or an integer value |
| `'/n'` | prints a number | `'\n'` |
| `'text\n'` | warning, prints a number | double quotes |
| `cin << x`, `cout >> x` | a long error about no matching operator | arrows point where the data goes |
| Typing `3.9` into an `int` | the next `cin` doesn't wait | leftover input, see §5.4 |
| `/* a /* b */ c */` | errors after the first `*/` | use `//` for normal comments |

---

## 13. Key Takeaways

- A program is **statements** grouped into **functions**, and it starts in `main`.
- Comments say **what** at the top, **how** inside, **why** on a statement.
- An **object** is storage for a value. A **variable** is an object with a name. Its **type** is fixed at compile-time.
- **Initialization** happens once, at creation. **Assignment** can happen any number of times after.
- Prefer **`int x { 5 };`** and **`int x {};`**. Braces reject narrowing conversions.
- `<<` sends data to `cout`. `>>` pulls it from `cin`. Both are **buffered**.
- Prefer `'\n'` to `std::endl`, which also flushes.
- `>>` skips leading whitespace, takes what fits, and **leaves the rest**. Failure sets the variable to 0.
- Reading an uninitialized variable is **undefined behavior**: anything can happen, including nothing visible.
- Names: lowercase start, descriptive, one consistent style.
- Operators have **return values** and sometimes **side effects**. `=` and `<<` can be chained because of what they return.
- An **expression** produces a value. An **expression statement** is an expression plus `;`.
- Build in small steps and compile after each.

---

## 14. Glossary

| Term | Definition |
|---|---|
| **Allocation** | Reserving storage for an object at runtime |
| **Arity** | The number of operands an operator takes |
| **Buffer** | Memory where input or output waits to be processed |
| **Copy-assignment** | Replacing a variable's value with a copy of another, using `=` |
| **Default-initialization** | Defining with no initializer. Usually leaves an `int` indeterminate |
| **Definition** | A statement that creates a variable or function, giving its name and type |
| **Direct-list-initialization** | Initializing with braces: `int x { 5 };` |
| **Expression** | Something that can be evaluated to a value |
| **Expression statement** | An expression followed by a semicolon |
| **Extraction operator** | `>>` |
| **Flush** | To send a buffer's contents to their destination |
| **Identifier** | A name in the program |
| **Implementation-defined** | Decided and documented by the compiler |
| **Indeterminate value** | The unpredictable value of an uninitialized variable |
| **Initializer** | The syntax that gives a variable its first value |
| **Insertion operator** | `<<` |
| **Instantiation** | Creating and initializing an object |
| **Keyword** | A word reserved by the language |
| **Literal** | A fixed value written directly in the code |
| **Narrowing conversion** | A conversion that can lose data, such as `double` to `int` |
| **Object** | A region of storage that can hold a value |
| **Operand** | An input to an operator |
| **Side effect** | An observable effect besides the return value |
| **Statement** | An instruction that performs an action |
| **Syntax error** | Code that breaks the grammar rules |
| **Undefined behavior** | The result of code the language gives no rules for |
| **Unspecified behavior** | Decided by the compiler, not necessarily documented |
| **Value-initialization** | Initializing with empty braces: zero for numbers |
| **Variable** | A named object |

---

## 15. Questions to Test Your Understanding

Answer without looking back. The learning plan's rule: if you miss more than about a quarter, reread only those lessons.

1. What is the difference between initialization and assignment, and how many times can each happen to one variable?

   <details>
   <summary>Answer</summary>

   Initialization gives a variable its first value as it's created, so it happens at most **once**. Assignment replaces the value of a variable that already exists, **any number of times**.

   </details>

2. Name each form and say what value the variable has: `int a;` `int b = 3;` `int c ( 3 );` `int d { 3 };` `int e {};`

   <details>
   <summary>Answer</summary>

   - `a`: default-initialization, **indeterminate** (inside a function)
   - `b`: copy-initialization, 3
   - `c`: direct-initialization, 3
   - `d`: direct-list-initialization, 3
   - `e`: value-initialization, 0

   </details>

3. Which of these compile, and what does each variable hold? `int a = 2.9;` `int b { 2.9 };` `int c ( 2.9 );`

   <details>
   <summary>Answer</summary>

   `a` and `c` compile and hold **2**: the fraction is dropped, not rounded. `b` **doesn't compile**, because list-initialization refuses narrowing conversions.

   </details>

4. What does this print if the user types `12abc` and presses Enter?

   ```cpp
   int x {};
   int y {};
   std::cin >> x;
   std::cin >> y;
   std::cout << x << ' ' << y << '\n';
   ```

   <details>
   <summary>Answer</summary>

   **`12 0`**. The first extraction takes `12` and stops at `a`. The second finds `abc` already waiting, so it doesn't wait for the user. Nothing fits an `int`, so it fails and sets `y` to 0.

   </details>

5. A classmate says, "My uninitialized variable always prints 0, so it's fine." What's wrong with that?

   <details>
   <summary>Answer</summary>

   Reading it is **undefined behavior**, and one possible symptom is looking correct. The value happens to be 0 with this compiler, these settings and this program. A release build, another compiler or an unrelated edit can change it. Fix: `int x {};`.

   </details>

6. Why does `x = y = 5;` work? What does `std::cout << a << b;` have in common with it?

   <details>
   <summary>Answer</summary>

   `=` groups right to left: `x = (y = 5)`. `y = 5` has the side effect of storing 5 and **returns `y`**, which is then assigned to `x`. `<<` groups left to right: `(std::cout << a) << b`. The first `<<` prints and **returns `std::cout`**, ready to be the left operand of the next. Both chain because of their return values.

   </details>

7. For each line, say whether it's a statement with no expression, a statement containing an expression, or an expression statement: (a) `int x;` (b) `int x { 5 };` (c) `x = 5;` (d) `std::cout << x;`

   <details>
   <summary>Answer</summary>

   - (a) a definition with **no expression** (`x` is just being named)
   - (b) a definition statement that **contains** the expression `5`
   - (c) an **expression statement**
   - (d) an **expression statement**: `<<` is an operator with two operands

   </details>

8. Give two differences between `'\n'` and `std::endl`. Which should you use by default?

   <details>
   <summary>Answer</summary>

   `std::endl` outputs a newline **and flushes the buffer**. `'\n'` only outputs a newline. `'\n'` is also shorter and can go inside text: `"Hi\n"`. Default to **`'\n'`**.

   </details>

9. Legal, unconventional or fine? `_apples`, `my name`, `3dPoint`, `numFruit`, `TotalCustomers`, `void`, `meters_of_pipe`

   <details>
   <summary>Answer</summary>

   - `_apples`: legal, unconventional (leading underscore)
   - `my name`: **illegal** (space)
   - `3dPoint`: **illegal** (starts with a digit)
   - `numFruit`: fine
   - `TotalCustomers`: legal, unconventional for a variable (starts uppercase)
   - `void`: **illegal** (keyword)
   - `meters_of_pipe`: fine

   </details>

10. Work this out by hand. What does it print?

    ```cpp
    #include <iostream>

    int main()
    {
        int x { 2 };
        int y { x * 3 };
        x = y - 1;
        std::cout << x + y << ' ';
        std::cout << (x = 1) << ' ' << y << '\n';
        return 0;
    }
    ```

    <details>
    <summary>Answer</summary>

    **`11 1 6`**. `y` is 6. `x` becomes 5. `5 + 6` is 11. `(x = 1)` stores 1 and returns `x`, so 1 prints. `y` is still **6**: it was computed once from the old `x`, and changing `x` later doesn't change `y`.

    </details>

11. Your compiler reports `expected ';' before 'return'` on line 9, and line 9 looks perfect. What do you do?

    <details>
    <summary>Answer</summary>

    Look at **line 8**, or the nearest non-blank line above. The compiler only discovers the missing semicolon when it reaches something that can't follow, here `return`.

    </details>

12. Rewrite these comments so they earn their place: `x = 0; // set x to 0` and `price = price * 1.05; // multiply price by 1.05`

    <details>
    <summary>Answer</summary>

    A statement comment should say **why**. For example: `x = 0; // new round, so the score starts over` and `price = price * 1.05; // add 5% GST`.

    </details>

---

## 16. Practice Ideas for Your Own Files

Small programs to write in this folder, in rough order of difficulty:

1. Ask for a width and a height, print the area and perimeter. Don't overwrite either input.
2. Ask for two numbers and print their sum and difference in full sentences.
3. Run a one-`cin` program with every input in §5.4's table. Predict each result before pressing Enter.
4. Turn on `-Wall -Wextra`, write `int x; std::cout << x;`, and read the warning. Then compile with `-Werror`.
5. Take any program you've written, delete one character, and learn what that error looks like. Start your mistakes log with it.

---

## 17. Where This Goes Next

- **[Chapter 2](../Chapter%202/Chapter%202%20-%20Functions%20and%20Files%20-%20Study%20Guide.md)**: writing your own functions and splitting a program over several files.
- **[Chapter 4](../Chapter%204/Chapter%204%20-%20Fundamental%20Data%20Types%20-%20Study%20Guide.md)**: the types beyond `int`, and why `3000000000` didn't fit.
- **[Chapter 6](../Chapter%206/Chapter%206%20-%20Operators%20-%20Study%20Guide.md)**: the full precedence rules and the operators with side effects.
- **[Chapter 9](../Chapter%209/Chapter%209%20-%20Error%20Detection%20and%20Handling%20-%20Study%20Guide.md)**: recovering from a failed `cin`.
- **[Week 1 build](../Weekly%20Practice%20Builds/week1_unit_converter/main.cpp)**: `io.cpp` is §5 of this guide, and `getValue()` is lesson 1.11 inside a function.
- **Your own files:** [Initialization.cpp](Initialization.cpp) (§4), [Variable Practice.cpp](Variable%20Practice.cpp) (§3–§4), [Hello World.cpp](../Chapter%200/Hello%20World.cpp) (§1–§2).

---

*End of Chapter 1. A program is statements inside functions, starting at `main`. Variables are named storage with a fixed type, and they should get a value in braces the moment they exist, because reading one without a value is undefined behavior. `cout` and `cin` move data out and in through buffers, and anything `cin` can't use stays behind. The rest is habit: clear names, useful comments, and compiling after every small change.*
