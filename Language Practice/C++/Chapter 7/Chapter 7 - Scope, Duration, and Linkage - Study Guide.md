# LearnCpp: Modern C++
## Chapter 7 — Scope, Duration, and Linkage
**Source:** [learncpp.com, Chapter 7](https://www.learncpp.com/#Chapter7), lessons 7.1 to 7.14 and the chapter quiz
**In the plan:** Monday, January 4, Week 2. Lesson 7.14 is marked *skim* ([Learning Plan](../Learning%20Plan.md))

---

**This chapter answers three questions about any name in a program.** They sound alike, and mixing them up is why the chapter has a reputation for being dry:

| Property | Question | Possible answers |
|---|---|---|
| **Scope** | Where in the code can I use this name? | block, global (file) |
| **Duration** | When is the object created and destroyed? | automatic, static, dynamic |
| **Linkage** | Do two declarations of this name, in different places, mean the same thing? | none, internal, external |

**Take an ordinary local variable:** block scope, automatic duration, no linkage. Everything else in the chapter is a variation on that.

| § | Topic | Lessons |
|---|---|---|
| **§1–§3** | Blocks, your own namespaces, local variables | 7.1–7.3 |
| **§4–§5** | Global variables and shadowing | 7.4–7.5 |
| **§6–§7** | Internal and external linkage | 7.6–7.7 |
| **§8–§10** | Why globals are a problem, and the good way to share constants | 7.8–7.10 |
| **§11–§12** | `static` locals, and one table that sums it all up | 7.11–7.12 |
| **§13–§14** | `using`, unnamed and inline namespaces | 7.13–7.14 |

**What you'll use every week:** keep variables local and in the smallest scope, put shared constants in a header as `inline constexpr`, write `std::`, and avoid non-const globals. **`static` has two different meanings** (§6 and §11), and that's the detail most worth getting straight.

**About this guide.** Written in its own words with its own examples. Programs were compiled with g++ 13.2 (`-std=c++20 -Wall -Wextra`), and the outputs shown are real. Points beyond the lessons are marked *(context)*.

---

## 1. Compound Statements, or Blocks (lesson 7.1)

A **block** is zero or more statements inside `{ }`, treated as a single statement. A function body is a block. No semicolon after the `}`.

**Blocks can be nested**, though functions can't. Their most common use is giving an `if` several statements.

**The nesting level** is how many blocks deep the code goes, counting the function body. **Keep it to 3 or less.** Past that, pull something out into its own function, or use early returns (§3.3 in [Chapter 8](../Chapter%208/Chapter%208%20-%20Control%20Flow%20-%20Study%20Guide.md)).

---

## 2. User-Defined Namespaces (lesson 7.2)

### 2.1 Making one

Two functions with the same name and parameters collide. A **namespace** keeps them apart:

```cpp
#include <iostream>

namespace Metric
{
    double freezing() { return 0.0; }
}

namespace Imperial
{
    double freezing() { return 32.0; }
}

int main()
{
    std::cout << Metric::freezing() << ' ' << Imperial::freezing() << '\n';
    return 0;
}
```

```text
0 32
```

**`::`** is the scope resolution operator. With nothing on its left, `::print()` means the one in the **global namespace**.

**Naming:** LearnCpp starts namespace names with a capital, like types. Lowercase is common too, as in `std`.

### 2.2 How a name is found

Inside a namespace, an unprefixed name is looked up **there first**, then in each enclosing namespace, and finally in the global one. To skip straight to the global one, write `::name`.

### 2.3 Namespaces and files

**Declarations in a header need the namespace too**, or the linker looks for a different function:

```cpp
// file: maths.h
#ifndef MATHS_H
#define MATHS_H

namespace Maths
{
    int add(int x, int y);
}

#endif
```

```cpp
// file: maths.cpp
#include "maths.h"

namespace Maths
{
    int add(int x, int y) { return x + y; }
}
```

```cpp
// file: main.cpp
#include "maths.h"
#include <iostream>

int main()
{
    std::cout << Maths::add(4, 3) << '\n';
    return 0;
}
```

```text
7
```

**One namespace can be spread over many blocks and files.** That's how `std` is split among all its headers.

⚠️ **Never add anything to `std`.** It's undefined behavior in nearly all cases.

### 2.4 Nested namespaces and aliases

```cpp
namespace Company::Tools            // C++17: same as nesting two blocks
{
    int version() { return 3; }
}

int getVersion()
{
    namespace Tools = Company::Tools;     // a short alias, for this block
    return Tools::version();
}
```

**When to use one:** code meant for others to use should always be in a namespace. In a small program, namespaces are for organizing. More than about three levels is too many.

---

## 3. Local Variables (lesson 7.3)

| Property | Local variable |
|---|---|
| **Scope** | **Block**: from its definition to the end of the block |
| **Duration** | **Automatic**: created at its definition, destroyed at the end of the block |
| **Linkage** | **None**: every declaration is a separate variable |

- Function parameters belong to the function body's block.
- Two variables in the same scope can't share a name.
- An inner block can use the outer block's variables, never the other way round.

**Define a variable in the smallest scope that works:**

```cpp
#include <iostream>

int main()
{
    int total { 0 };                 // needed after the block: outside
    {
        int bonus { 5 };             // needed only here: inside
        total += bonus;
    }
    std::cout << total << '\n';
    return 0;
}
```

```text
5
```

Less code can touch it, and there's less to keep in mind. But don't make a block *only* to limit a variable's scope. If you feel you need one, it's probably a function.

---

## 4. Global Variables (lesson 7.4)

**A global variable is defined outside every function**, usually below the includes.

| Property | Global variable |
|---|---|
| **Scope** | **Global** (also called file scope): from its declaration to the end of the file |
| **Duration** | **Static**: created before `main` starts, destroyed after it ends |
| **Linkage** | external by default; internal if `const`, `constexpr` or `static` |

```cpp
#include <iostream>

int g_counter {};                    // global: g_ prefix says so
constexpr double pi { 3.14159 };     // constant global: no problem

void bump()
{
    ++g_counter;
}

int main()
{
    bump();
    bump();
    std::cout << g_counter << ' ' << pi << '\n';
    return 0;
}
```

```text
2 3.14159
```

**Differences from locals:**

- **Zero-initialized by default.** An uninitialized `int` global is 0, where a local is indeterminate. Initialize it anyway.
- Prefix with **`g_`** if it isn't constant.
- **Put globals in a namespace** rather than the global one. They keep static duration.
- Constants must be initialized, as always.

**Avoid non-const globals** (§8). Constant ones are fine.

---

## 5. Variable Shadowing (lesson 7.5)

A name in an inner scope **hides** the same name outside it:

```cpp
#include <iostream>

int main()
{
    int apples { 5 };
    {
        std::cout << apples << '\n';     // outer: 5
        int apples { 0 };                // a new variable that hides it
        apples = 10;
        std::cout << apples << '\n';     // inner: 10
    }
    std::cout << apples << '\n';         // outer again, unchanged
    return 0;
}
```

```text
5
10
5
```

If the inner line had been `apples = 10;` with no `int`, it would have changed the outer one. **One word, very different result.**

A local can hide a global too. `::name` still reaches the global.

**Avoid shadowing.** g++'s `-Wshadow` reports it. The `g_` prefix prevents the global kind.

---

## 6. Internal Linkage (lesson 7.6)

**Linkage** decides whether declarations of the same name in **different scopes or files** refer to the same thing.

**Internal linkage** means "private to this file". Two files can each have their own, with no conflict:

```cpp
static int g_x { 1 };          // static makes a global internal
const int g_y { 2 };           // const globals are internal by default
constexpr int g_z { 3 };       // so are constexpr ones

static int helper(int x)       // an internal function
{
    return x + g_x;
}
```

⚠️ **At global level, `static` means "internal linkage".** It has nothing to do with staying constant. Inside a function it means something else (§11).

**Why use it?** To keep helpers out of other files' reach, and to rule out collisions. **The modern way is an unnamed namespace** (§14), which does the same for everything inside it.

**This is why constants can go in headers.** `const` globals are internal, so each file that includes them gets its own copy, and the one definition rule isn't broken.

---

## 7. External Linkage and `extern` (lesson 7.7)

**External linkage** means the linker can see it, so other files can use it through a **forward declaration**. Functions and non-const globals are external by default.

```cpp
// file: data.cpp
int g_score { 7 };                    // external by default
extern const int g_limit { 100 };     // const needs extern to become external
```

```cpp
// file: main.cpp
#include <iostream>

extern int g_score;                   // forward declarations: no initializer
extern const int g_limit;

int main()
{
    std::cout << g_score << ' ' << g_limit << '\n';
    return 0;
}
```

```text
7 100
```

**`extern` also has two meanings:**

| | With an initializer | Without one |
|---|---|---|
| **Means** | "define this, with external linkage" | "this is defined elsewhere" (a forward declaration) |
| **Use on** | `const` globals only | any external global |

Variables need `extern` in a forward declaration, because `int g_score;` alone would be a definition. Functions don't, because the missing body makes it clear.

⚠️ **A `constexpr` variable can't be forward declared as `constexpr`**, since the compiler has to see the value. That's the problem §10 solves.

---

## 8. Why Non-Const Globals Are "Evil" (lesson 7.8)

### 8.1 The main reason

**Any function can change them, and a call doesn't show it.**

```cpp
#include <iostream>

int g_mode { 1 };

void doSomething()          // nothing here tells the caller g_mode is involved
{
    g_mode = 2;
}

int main()
{
    g_mode = 1;
    doSomething();
    if (g_mode == 1)
        std::cout << "No threat\n";
    else
        std::cout << "Launching missiles\n";
    return 0;
}
```

```text
Launching missiles
```

With a local variable, you only need to read one function to know what can happen to it. With a global, you need to read the whole program.

They also make functions **less reusable and harder to test**, since the result depends on more than the arguments.

### 8.2 The initialization order problem

Globals are initialized **before `main`**. Within a file, that's top to bottom. **Between files the order isn't defined.** If a global in `a.cpp` is initialized from one in `b.cpp`, it may be read before it's ready. (Compile-time constants don't have this problem.)

**Don't initialize a global from a global in another file.**

### 8.3 When one is acceptable

Both should be true: there will only ever be **one** of the thing it represents, and it's used **throughout** the program. A log file is the usual example, and `std::cout` is itself a global.

**If you must have one:**

1. Give it a `g_` prefix, and put it in a namespace.
2. Make it internal, and give access through functions.
3. **Pass it as an argument** to functions that need it, instead of using it directly inside them.

*The lesson's joke: What's the best naming prefix for a global variable? `//`*

---

## 9. Inline Functions and Variables (lesson 7.9)

### 9.1 What the word used to mean

Calling a function has a small cost, or **overhead**. **Inline expansion** replaces a call with the function's code. The `inline` keyword was once a request for that. **Modern compilers decide for themselves and mostly ignore the request, so don't use it for speed.**

### 9.2 What it means now

**`inline` means "this may be defined in more than one file".** The linker merges the copies.

```cpp
#ifndef CIRCLE_H
#define CIRCLE_H

inline double circleArea(double radius)     // a full definition in a header: allowed
{
    return 3.14159 * radius * radius;
}

#endif
```

Without `inline`, two `.cpp` files including this would give a "multiple definition" link error (Chapter 2 §12.3).

**Two conditions:** the compiler must see the full definition in every file that uses it, and **all the definitions must be identical**, or it's undefined behavior. Putting it in a header takes care of both.

**Already inline without the keyword:** `constexpr` functions, functions defined inside a class (Chapter 14), and function templates in effect (Chapter 11).

⚠️ **`constexpr` *variables* are not automatically inline.**

**Inline variables** (C++17) work the same way, and §10 is their main use.

**Your Week 2 build has one ready-made:** `inline int randomInt(...)` in [random_number.h](../Weekly%20Practice%20Builds/week2_guessing_game/random_number.h).

**Why not make everything inline and skip `.cpp` files?** Changing the header would recompile every file that includes it, and compiling gets slower.

---

## 10. Sharing Constants Across Files (lesson 7.10)

**The modern answer, C++17 and later:**

```cpp
// file: constants.h
#ifndef CONSTANTS_H
#define CONSTANTS_H

#include <string_view>

namespace constants
{
    inline constexpr double gravity { 9.8 };
    inline constexpr int maxGuesses { 7 };
    inline constexpr std::string_view appName { "Guesser" };
}

#endif
```

```cpp
// file: main.cpp
#include "constants.h"
#include <iostream>

int main()
{
    std::cout << constants::appName << ' ' << constants::maxGuesses << '\n';
    return 0;
}
```

```text
Guesser 7
```

**How it beats the older ways:**

| Approach | Copies in the program | Usable at compile-time everywhere? | Edit recompiles |
|---|---|---|---|
| `constexpr` in a header | one per file | yes | every includer |
| `extern const` in a header, defined in a `.cpp` | **one** | only in that `.cpp` | one file |
| **`inline constexpr` in a header** | **one** | **yes** | every includer |

**Use the third.** The first is fine for small programs.

---

## 11. Static Local Variables (lesson 7.11)

⚠️ **On a local variable, `static` means static duration**: it's created once and lasts to the end of the program. Its scope is still the block.

```cpp
#include <iostream>

void incrementNormal()
{
    int value { 1 };            // new each call
    ++value;
    std::cout << value << ' ';
}

void incrementStatic()
{
    static int s_value { 1 };   // initialized once, on the first call
    ++s_value;
    std::cout << s_value << ' ';
}

int main()
{
    incrementNormal();
    incrementNormal();
    incrementNormal();
    std::cout << '\n';

    incrementStatic();
    incrementStatic();
    incrementStatic();
    std::cout << '\n';
    return 0;
}
```

```text
2 2 2 
2 3 4 
```

**On later calls the initializer is skipped**, and the variable has its previous value. Prefix: `s_`.

**Good uses:**

- **ID generators:**
  ```cpp
  int generateId()
  {
      static int s_nextId { 0 };
      return s_nextId++;            // give out the old value, then move on
  }
  ```
- **A `const` that's expensive to create**, so it's done only once.
- **A random number engine** that has to keep its state between calls. This answers the question in `random_number.h`: *"what would go wrong if the engine were not static?"* It would be reseeded on every call (lesson 8.14).

**Bad use:** changing what a function does depending on how often it's been called, such as printing a different prompt the second time. It can't be reset, and nothing in the call shows it. Use a parameter.

---

## 12. Summary Table (lesson 7.12)

| Kind | Example | Scope | Duration | Linkage |
|---|---|---|---|---|
| Local variable | `int x;` | block | automatic | none |
| Static local | `static int s_x;` | block | **static** | none |
| Parameter | `void f(int x)` | block | automatic | none |
| Non-const global | `int g_x;` | global | static | **external** |
| Internal non-const global | `static int g_x;` | global | static | internal |
| Const global | `const int g_x { 1 };` | global | static | internal |
| External const global | `extern const int g_x { 1 };` | global | static | external |
| Inline const global | `inline constexpr int g_x { 1 };` | global | static | external |

**What `static` does depends on where it is:**

| Where | Changes | To |
|---|---|---|
| on a **global** variable or function | **linkage** | internal |
| on a **local** variable | **duration** | static |
| on a class member (Chapter 15) | something else again | shared by all objects |

`static`, `extern` and `mutable` are known as **storage class specifiers**. (Dynamic duration is for objects you create with `new`, Chapter 19.)

---

## 13. `using` Declarations and Directives (lesson 7.13)

A **qualified name** has its scope attached (`std::cout`). An **unqualified** one doesn't (`cout`).

| | Using-declaration | Using-directive |
|---|---|---|
| **Looks like** | `using std::cout;` | `using namespace std;` |
| **Brings in** | one name | **every** name in the namespace |
| **On a conflict** | your one name wins | ambiguous: an error, or silently the wrong function |
| **Verdict** | acceptable in a `.cpp`, below the includes | **avoid** |

**Why the directive is worse than it looks:**

- You can't tell where a name came from.
- A library update can add a name that clashes with yours. Your code breaks although you didn't touch it.
- It can change *which* overload is called without any error.

**Both follow scope rules**: put one inside a block and it applies only there. **There's no way to cancel one**, so keep the block small.

⚠️ **Never put either in a header, or above an `#include`.**

**Exception:** `using namespace std::string_literals;` (and the like) for the `s` and `sv` suffixes.

---

## 14. Unnamed and Inline Namespaces (lesson 7.14, skim)

**Unnamed namespace:** everything inside has **internal linkage**. It's the modern replacement for marking things `static` one at a time.

```cpp
#include <iostream>

namespace
{
    void helper()                   // private to this file
    {
        std::cout << "helping\n";
    }
}

int main()
{
    helper();                       // no prefix needed
    return 0;
}
```

```text
helping
```

Use it in `.cpp` files for helpers. **Not in headers**: every includer would get its own copy.

**Inline namespace:** used by libraries to manage versions. `inline namespace V2 { }` makes V2's content the default while `V1::` stays available. You won't need to write one.

---

## 15. Common Mistakes

| Mistake | Result | Fix |
|---|---|---|
| `int x { 1 };` in an inner block where you meant `x = 1;` | shadows, and the outer one never changes | drop the `int` |
| Thinking `static` on a global means "constant" | it means "this file only" | `constexpr` |
| Expecting a static local to be reset on each call | initialized only once | ordinary local |
| Function body in a header without `inline` | multiple definition | `inline`, or move it to a `.cpp` |
| Header declares `int add(...)`, `.cpp` defines `Maths::add` | undefined reference | the same namespace in both |
| `int g_x;` in a header | multiple definition | don't. Or `extern` in the header and define it once |
| `extern int g_x { 5 };` meant as a declaration | it's a definition | leave out the initializer |
| `extern constexpr int x;` | compile error | `inline constexpr` in the header |
| `using namespace std;` in a header | affects everyone who includes it | delete it |
| Adding to `namespace std` | undefined behavior | use your own |

---

## 16. Key Takeaways

- **Scope** is where the name works, **duration** is when the object lives, **linkage** is whether other declarations mean the same thing.
- Locals: block scope, automatic duration, no linkage. Give them the smallest scope you can.
- Globals: global scope, static duration. Non-const ones are external, `const` and `constexpr` ones internal.
- **`static` on a global changes linkage. On a local it changes duration.**
- Non-const globals make programs hard to reason about, because anything can change them.
- **`inline`** today means "may be defined in several files, identically".
- Share constants as **`inline constexpr`** in a namespace in a header.
- A static local is initialized once and keeps its value.
- Avoid shadowing. Avoid `using namespace`.
- Use an unnamed namespace for a `.cpp` file's private helpers.

---

## 17. Glossary

| Term | Definition |
|---|---|
| **Automatic duration** | Created at definition, destroyed at the end of the block |
| **Block** | Statements inside `{ }`, treated as one |
| **Block scope** | Usable from the definition to the end of the block |
| **External linkage** | Visible to other files through a declaration |
| **Global variable** | A variable defined outside any function |
| **Global scope** | Usable from the declaration to the end of the file |
| **Inline expansion** | Replacing a call with the function's code |
| **Inline function / variable** | One that may be defined in several files |
| **Internal linkage** | Visible only within its own file |
| **Linkage** | Whether the same name elsewhere refers to the same entity |
| **Namespace alias** | A shorter name for a namespace |
| **Nesting level** | How deeply blocks are nested |
| **Qualified name** | A name with its scope attached |
| **Shadowing** | An inner name hiding an outer one |
| **Static duration** | Exists for the whole program |
| **Static local variable** | A local that keeps its value between calls |
| **Storage class specifier** | `static`, `extern`, `mutable` and `thread_local` |
| **Unnamed namespace** | A namespace whose contents are private to the file |
| **Using-declaration** | Makes one name available without its prefix |
| **Using-directive** | Makes a whole namespace available without prefixes |

---

## 18. Questions to Test Your Understanding

1. Give the scope, duration and linkage of each:

   ```cpp
   int g_a {};
   static int g_b {};
   constexpr int g_c { 1 };

   void f(int d)
   {
       static int s_e {};
       int h {};
   }
   ```

   <details>
   <summary>Answer</summary>

   | | Scope | Duration | Linkage |
   |---|---|---|---|
   | `g_a` | global | static | external |
   | `g_b` | global | static | internal |
   | `g_c` | global | static | internal |
   | `d` | block (the function's) | automatic | none |
   | `s_e` | block | static | none |
   | `h` | block | automatic | none |

   </details>

2. What does this print?

   ```cpp
   #include <iostream>

   int x { 1 };

   int main()
   {
       int x { 2 };
       {
           x = 3;
           int x { 4 };
           ::x = 5;
           std::cout << x << ' ';
       }
       std::cout << x << ' ' << ::x << '\n';
       return 0;
   }
   ```

   <details>
   <summary>Answer</summary>

   **`4 3 5`**. `x = 3` changes `main`'s `x`, because the inner one doesn't exist yet. The inner `x` is 4. `::x` is the global, now 5.

   </details>

3. What are the two effects of the keyword `static`, and which one is in `static int generateId()`? Which is in `static int s_id { 0 };` inside a function?

   <details>
   <summary>Answer</summary>

   On a global variable or a **function**, it gives **internal linkage**: `generateId` can be used only in its own file. On a **local variable**, it gives **static duration**: `s_id` is created once and keeps its value between calls.

   </details>

4. What does this print?

   ```cpp
   #include <iostream>

   int next()
   {
       static int s_n { 10 };
       s_n += 5;
       return s_n;
   }

   int main()
   {
       next();
       next();
       std::cout << next() << '\n';
       return 0;
   }
   ```

   <details>
   <summary>Answer</summary>

   **25.** `s_n` starts at 10 once, and grows to 15, 20, then 25. An ordinary local would give 15.

   </details>

5. `settings.h` contains `constexpr int width { 80 };` and is included by ten files. How many copies are there? How do you get one, and still use it at compile-time?

   <details>
   <summary>Answer</summary>

   **Ten**, one per file, because `constexpr` globals have internal linkage. (The compiler often optimizes them away.) Make it `inline constexpr int width { 80 };`: one shared copy, and every file still sees the value.

   </details>

6. Why does a `constexpr` variable declared `extern` in a header not help with something like an array length in `main.cpp`?

   <details>
   <summary>Answer</summary>

   `main.cpp` sees only the declaration, not the value. The compiler needs the value at that point, and it compiles one file at a time. In fact the declaration has to be `extern const`, since `constexpr` can't be forward declared.

   </details>

7. Your program has `int g_total { g_base * 2 };` in `a.cpp`, and `g_base` is a non-const global in `b.cpp` that's initialized by calling a function. It sometimes gives 0. Why?

   <details>
   <summary>Answer</summary>

   The order globals are initialized in, **between files**, isn't defined. If `a.cpp`'s goes first, `g_base` is still zero-initialized, and `0 * 2` is 0. Use a local, or a function that returns the value.

   </details>

8. A colleague adds `inline` to a function in a `.cpp` file "to make it faster". What do you say?

   <details>
   <summary>Answer</summary>

   It won't. Modern compilers choose what to expand and mostly ignore the hint. `inline` now means the function may be defined in more than one file, which doesn't matter in a `.cpp`. Take it out, and measure if speed really is a problem.

   </details>

9. Rewrite this so the function doesn't depend on a global:

   ```cpp
   double g_taxRate { 0.05 };

   double addTax(double price)
   {
       return price * (1.0 + g_taxRate);
   }
   ```

   <details>
   <summary>Answer</summary>

   ```cpp
   double addTax(double price, double taxRate)
   {
       return price * (1.0 + taxRate);
   }
   ```

   Now the call shows everything the result depends on, and it can be tested with any rate. If the rate never changes, `constexpr double taxRate { 0.05 };` is fine as a global.

   </details>

10. `helpers.cpp` and `main.cpp` each define `void log()`, for different purposes, and the link fails. Give two fixes that don't rename anything.

    <details>
    <summary>Answer</summary>

    Give them **internal linkage** by putting each in an unnamed namespace (or marking them `static`), if each is used only in its own file. Or put them in **different named namespaces**, if other files need to call them.

    </details>

---

## 19. Practice Ideas for Your Own Files

1. Read two numbers called `smaller` and `larger`. If they're the wrong way round, swap them in a nested block with a temporary variable, and comment where each variable dies.
2. Make the three-file `Maths` example, add a `subtract`, then deliberately leave the namespace out of the `.cpp` and read the linker error.
3. Write `generateId()` and call it from two different functions.
4. Make a `constants.h` for the Week 2 guessing game. The number range and maximum number of guesses belong there.

---

## 20. Where This Goes Next

- **[Chapter 2](../Chapter%202/Chapter%202%20-%20Functions%20and%20Files%20-%20Study%20Guide.md)**: the one definition rule (§7.4) is the reason linkage and `inline` matter.
- **[Chapter 8](../Chapter%208/Chapter%208%20-%20Control%20Flow%20-%20Study%20Guide.md)**: loops, where defining variables in the smallest scope pays off, and the static random engine.
- **[Chapter 11](../Chapter%2011/Chapter%2011%20-%20Function%20Overloading%20and%20Function%20Templates%20-%20Study%20Guide.md)**: templates in headers, another exception to "no definitions in headers".
- **[Chapter 15](../Chapter%2015/Chapter%2015%20-%20More%20on%20Classes%20-%20Study%20Guide.md)**: `static` members, the keyword's third meaning. The Week 3 bank account uses one to hand out IDs.
- **[Week 2 build](../Weekly%20Practice%20Builds/week2_guessing_game/random_number.h)**: `inline` and a `static` local in eight lines.

---

*End of Chapter 7. Ask of any name: where can I use it, when does it exist, and does the same name elsewhere mean the same thing? Keep things local, keep constants shared through `inline constexpr`, and treat changeable globals as a last resort. Remember that `static` answers a different question depending on where you write it.*
