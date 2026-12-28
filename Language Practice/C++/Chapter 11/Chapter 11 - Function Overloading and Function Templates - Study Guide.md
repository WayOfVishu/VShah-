# LearnCpp: Modern C++
## Chapter 11 — Function Overloading and Function Templates (with F.1, Constexpr Functions)
**Source:** [learncpp.com, Chapter 11](https://www.learncpp.com/#Chapter11), lessons 11.1 to 11.10 and the chapter quiz, plus lesson [F.1](https://www.learncpp.com/cpp-tutorial/constexpr-functions/)
**In the plan:** Thursday, January 7, Week 2. Lessons F.2 to F.4 are skipped for now ([Learning Plan](../Learning%20Plan.md))

---

**The problem:** `add(int, int)` doesn't work for `double`. Writing `addInt`, `addDouble`, `addFloat` is ugly. C++ has two answers:

| | Overloading (§1–§5) | Templates (§6–§10) |
|---|---|---|
| **You write** | several functions with one name | one pattern |
| **The compiler** | picks the best match | **generates** a function for each type |
| **Use when** | each type needs **different** code | the code is the **same** for every type |

| § | Topic | Lessons |
|---|---|---|
| **§1–§3** | Overloading: what's allowed, and how a match is chosen | 11.1–11.3 |
| **§4–§5** | Deleting functions, default arguments | 11.4–11.5 |
| **§6–§9** | Function templates | 11.6–11.9 |
| **§10** | Templates across files | 11.10 |
| **§11** | `constexpr` functions | F.1 |

**The hard part is §3**, how the compiler chooses. If you remember only one thing from it: *exact match first, then promotions, then conversions, and a tie is an error.*

**The other thing that surprises everyone is §10:** a template's full definition goes in the **header**. The Week 2 build asks you why in [largest.h](../Weekly%20Practice%20Builds/week2_guessing_game/largest.h).

**About this guide.** Written in its own words with its own examples. Programs were compiled with g++ 13.2 (`-std=c++20 -Wall -Wextra`), and the outputs shown are real. Points beyond the lessons are marked *(context)*.

---

## 1. Function Overloading (lesson 11.1)

**Several functions can share a name if their parameters differ:**

```cpp
#include <iostream>

int add(int x, int y)
{
    return x + y;
}

double add(double x, double y)
{
    return x + y;
}

int main()
{
    std::cout << add(1, 2) << '\n';          // int version
    std::cout << add(1.5, 2.25) << '\n';     // double version
    return 0;
}
```

```text
3
3.75
```

Matching a call to one of them is **overload resolution**. It's done by the compiler, so there's no cost at runtime.

You've been using this all along: `operator<<` is overloaded for `int`, `double`, `char`, strings and more.

---

## 2. What Makes Overloads Different (lesson 11.2)

| Property | Counts? |
|---|---|
| Number of parameters | **yes** |
| Types of parameters | **yes** |
| Return type | **no** |
| Parameter names | no |
| Top-level `const` on a value parameter | no: `f(int)` and `f(const int)` are the same |
| Type aliases | no: an alias isn't a new type |

```cpp
// does not compile: they differ only in return type
int getRandom();
double getRandom();
```

**Why not the return type?** In `getRandom();` nothing says which was wanted.

A function's **signature** is the parts that count: name, number and types of parameters. The compiler builds a unique internal name from it (**name mangling**), which is why linker errors look like `_Z3addii`.

---

## 3. How the Compiler Chooses (lesson 11.3)

### 3.1 The steps

The compiler tries each step on all the overloads and **stops at the first step that finds a match**:

| Step | Looks for | Example |
|---|---|---|
| **1** | **Exact match**, including trivial changes such as adding `const` or making a reference | `f(int)` for `f(5)` |
| **2** | Match by **promotion** | `f(int)` for `f('a')` |
| **3** | Match by **numeric conversion** | `f(double)` for `f(5)` |
| **4** | Match by **user-defined conversion** | from your own classes, Chapter 14 |
| **5** | Match with `...` (ellipsis) | rare |
| **6** | nothing | **compile error** |

At any step:

- **one match:** that function is called
- **more than one:** **ambiguous match**, a compile error
- **none:** next step

```cpp
#include <iostream>

void show(int x)    { std::cout << "int " << x << '\n'; }
void show(double x) { std::cout << "double " << x << '\n'; }

int main()
{
    show(5);         // step 1: exact
    show('a');       // step 2: char promotes to int
    show(1.5f);      // step 2: float promotes to double
    return 0;
}
```

```text
int 5
int 97
double 1.5
```

**This is why [Chapter 10 §2](../Chapter%2010/Chapter%2010%20-%20Type%20Conversion,%20Aliases,%20and%20Deduction%20-%20Study%20Guide.md) separates promotions from conversions.** `char` → `int` is a promotion and `char` → `double` isn't, so `show('a')` has one clear winner.

### 3.2 Ambiguity

```cpp
// does not compile: call of overloaded 'show(long int)' is ambiguous
void show(int x) { }
void show(double x) { }

int main()
{
    show(5L);        // long to int and long to double are both numeric conversions
    return 0;
}
```

**No match is better than another within the same step.** "Closer" types and "less loss" don't count.

**Ways to fix it:** add an overload for that exact type, cast the argument (`show(static_cast<int>(x))`), or use a literal suffix.

### 3.3 Several arguments

The rules are applied to each argument. The winner must be **at least as good for every argument, and better for at least one**. If one function is better for the first and another for the second, it's ambiguous.

---

## 4. Deleting Functions (lesson 11.4)

To forbid a call that would otherwise work by conversion, use `= delete`:

```cpp
#include <iostream>

void printInt(int x)
{
    std::cout << x << '\n';
}

void printInt(char) = delete;       // calls with a char are now errors
void printInt(bool) = delete;

int main()
{
    printInt(97);
    return 0;
}
```

```text
97
```

`printInt('a')` now fails with "use of deleted function". **`= delete` means "I forbid this", not "this doesn't exist".** The deleted function takes part in overload resolution, and if it wins, compilation stops.

The usual use comes later, with classes: preventing copies (lesson 14.14).

---

## 5. Default Arguments (lesson 11.5)

```cpp
#include <iostream>

void order(int coffees, int sugars = 1, int milks = 0)
{
    std::cout << coffees << ' ' << sugars << ' ' << milks << '\n';
}

int main()
{
    order(1);              // 1 1 0
    order(1, 2);           // 1 2 0
    order(1, 2, 3);        // 1 2 3
    return 0;
}
```

```text
1 1 0
1 2 0
1 2 3
```

**The rules:**

- The compiler **fills in the missing arguments at the call**.
- **Defaults go on the right.** Once a parameter has one, so must everything after it.
- **No skipping:** you can't write `order(1, , 3)`.
- They must be written with `=`, not braces.
- **Write the default once.** If there's a forward declaration in a header, it goes **there**, not in the `.cpp`, so callers can see it.

Put the parameter people change most often furthest left.

⚠️ **They can cause ambiguity with overloads:**

```cpp
// does not compile: f(1) could be either one
void f(int x) { }
void f(int x, int y = 10) { }

int main()
{
    f(1);
    return 0;
}
```

---

## 6. Function Templates (lesson 11.6)

### 6.1 The idea

`max(int, int)` and `max(double, double)` have identical bodies. A **function template** writes it once, with a placeholder for the type:

```cpp
template <typename T>            // T is a type to be filled in later
T max(T x, T y)
{
    return (x < y) ? y : x;
}
```

- `template <typename T>` is the **template parameter declaration**. It introduces `T` for this one template.
- `T` is a **type template parameter**. It stands for whatever type the call uses.
- `class` can be written in place of `typename` there. It means exactly the same. Prefer `typename`.

**A template isn't a function.** It's a recipe the compiler uses to make them.

**Naming:** a single capital letter (`T`, `U`) when any reasonable type will do, or a descriptive name (`Allocator`, `TNumber`) when it has special requirements.

### 6.2 Benefits and costs

**For:** one definition to write and fix, works with types that didn't exist when it was written, and no runtime cost.

**Against:** a function is generated for every type used, so programs can get bigger and builds slower, and the error messages are long. When you meet one, look for the first line that mentions *your* file.

**The usual advice:** write an ordinary function first. Turn it into a template when you need it for a second type.

---

## 7. Using a Template: Instantiation (lesson 11.7)

### 7.1 Calling it

```cpp
#include <iostream>

template <typename T>
T largest(T x, T y)
{
    return (x < y) ? y : x;
}

int main()
{
    std::cout << largest<int>(1, 2) << '\n';     // type given explicitly
    std::cout << largest(3, 7) << '\n';          // deduced: int
    std::cout << largest(2.5, 1.5) << '\n';      // deduced: double
    return 0;
}
```

```text
2
7
2.5
```

The first time `largest<int>` is needed, the compiler makes a real function by replacing `T` with `int`. That's **instantiation**, and the result is a **function instance**. Later calls with the same type reuse it. **A template that's never used generates no code.**

Working out `T` from the arguments is **template argument deduction**.

| Call | Considers |
|---|---|
| `largest<int>(1, 2)` | only the template, with `T` as `int` |
| `largest<>(1, 2)` | only templates, with `T` deduced |
| `largest(1, 2)` | templates **and** ordinary functions. **An ordinary function wins a tie** |

**Use the last form** unless you have a reason not to.

### 7.2 Not every type works

`T` is replaced blindly, and then the result has to compile:

```cpp
// does not compile: a std::string can't have 1 added to it
#include <string>

template <typename T>
T addOne(T x)
{
    return x + 1;
}

int main()
{
    std::string s { "Hello" };
    addOne(s);
    return 0;
}
```

⚠️ **It can also compile and make no sense.** `addOne("Hello")` treats the text as a pointer, moves along one character, and gives `ello`. You can forbid a type by deleting a **specialization**: `template <> const char* addOne(const char* x) = delete;`.

### 7.3 Other points

- A template can mix `T` with ordinary parameters: `template <typename T> void repeat(T x, int times)`.
- ⚠️ **Each instance has its own `static` locals.** `f<int>` and `f<double>` don't share a counter, because they're different functions.
- **Generic programming** is writing code this way, focused on the logic and not on the types.

---

## 8. Several Template Types (lesson 11.8)

### 8.1 The problem

```cpp
// does not compile: T can't be int and double at the same time
template <typename T>
T largest(T x, T y) { return (x < y) ? y : x; }

int main()
{
    largest(2, 3.5);
    return 0;
}
```

⚠️ **Deduction does no type conversions.** Your ordinary `largest(double, double)` would accept `2`. The template won't.

### 8.2 Three fixes

1. Cast an argument: `largest(static_cast<double>(2), 3.5)`
2. Give the type: `largest<double>(2, 3.5)`. Now it's known, so conversion is allowed
3. **Use two type parameters:**

```cpp
#include <iostream>

template <typename T, typename U>
auto largest(T x, U y)                  // auto: the common type of both
{
    return (x < y) ? y : x;
}

int main()
{
    std::cout << largest(2, 3.5) << '\n';
    std::cout << largest(4.5, 2) << '\n';
    return 0;
}
```

```text
3.5
4.5
```

### 8.3 Why `auto` for the return type

With `T` as the return type, `largest(2, 3.5)` would return an `int`: 3. `auto` gives the common type, `double`. (`std::common_type_t<T, U>` is the explicit version.)

### 8.4 Abbreviated templates (C++20)

`auto` parameters are a short way to write the same thing:

```cpp
auto largest(auto x, auto y)            // each auto is a separate type parameter
{
    return (x < y) ? y : x;
}
```

Good with **one** `auto` parameter, or when the types are meant to be independent. If both must be the **same** type, you still need `template <typename T>`.

**Templates can be overloaded too**, and the more specific one that matches is preferred.

---

## 9. Non-Type Template Parameters (lesson 11.9)

A template parameter can be a **value** instead of a type. You've used one: the 8 in `std::bitset<8>`.

```cpp
#include <iostream>

template <int N>
constexpr int factorial()
{
    static_assert(N >= 0, "factorial needs a non-negative number");

    int product { 1 };
    for (int i { 2 }; i <= N; ++i)
        product *= i;
    return product;
}

int main()
{
    std::cout << factorial<5>() << '\n';
    // factorial<-1>();          // compile error, with the message above
    return 0;
}
```

```text
120
```

- The value must be a **constant expression**, since it's used while compiling.
- It can be an integral type, an enum, and since C++20 a floating point type, among others.
- **`N`** is the usual name for an `int`.

**What it gives you:** function parameters can't be `constexpr`, so they can't be used in a `static_assert` or as an array size. A template value can. **You'll use it most with `std::array<int, 5>`** in Chapter 17.

---

## 10. Templates in Several Files (lesson 11.10)

⚠️ **Put the whole template definition in the header.**

```cpp
// file: largest.h
#ifndef LARGEST_H
#define LARGEST_H

template <typename T>
T largest(T a, T b)
{
    return (a < b) ? b : a;
}

#endif
```

```cpp
// file: main.cpp
#include "largest.h"
#include <iostream>

int main()
{
    std::cout << largest(3, 7) << '\n';
    return 0;
}
```

```text
7
```

**Why the usual `.h` and `.cpp` split fails:**

1. In `main.cpp`, the compiler sees only a declaration. It can't generate `largest<int>` without the body, so it leaves it to the linker.
2. In `largest.cpp`, it sees the body, but nothing there *uses* `largest<int>`, so it generates nothing.
3. The linker looks for `largest<int>`, and nobody made it: **undefined reference**.

**What about the one definition rule?** Templates are allowed to be defined in several files, as long as the definitions are identical. Functions made from them are treated as **inline**.

---

## 11. Constexpr Functions (lesson F.1)

### 11.1 The problem and the solution

An ordinary function call isn't a constant expression, so it can't initialize a `constexpr` variable. **Mark the function `constexpr`** and it can:

```cpp
#include <iostream>

constexpr double circleArea(double radius)
{
    constexpr double pi { 3.14159 };
    return pi * radius * radius;
}

int main()
{
    constexpr double fixed { circleArea(2.0) };      // worked out by the compiler
    std::cout << fixed << '\n';

    double r { 3.0 };                                // not constant
    std::cout << circleArea(r) << '\n';              // same function, at runtime
    return 0;
}
```

```text
12.5664
28.2743
```

### 11.2 What `constexpr` means on a function

**"It *can* be evaluated at compile-time", not "it will be".**

| Call | When is it evaluated? |
|---|---|
| Constant arguments, where a constant is **required** (`constexpr` variable, `static_assert`) | compile-time, always |
| Constant arguments, elsewhere | the compiler's choice |
| Non-constant arguments | runtime, as an ordinary function |

**To run at compile-time**, the arguments must be constant expressions and everything it does must be possible at compile-time. No input or output, for example.

**Other facts:**

- `constexpr` functions are **implicitly inline**, so they can go in headers. In fact they need to: the compiler has to see the body to evaluate it.
- Their **parameters aren't `constexpr`**, even when the arguments are.
- *(C++20 also has `consteval`, for functions that **must** run at compile-time. That's lesson F.2, which the plan skips.)*

**When to use it:** small functions that only calculate a result from their arguments. It costs nothing at runtime, and lets you test with `static_assert`:

```cpp
constexpr bool isEven(int x)
{
    return x % 2 == 0;
}

static_assert(isEven(4));
static_assert(!isEven(-3));      // tests that run every time you compile
```

---

## 12. Common Mistakes

| Mistake | Result | Fix |
|---|---|---|
| Overloads that differ only in return type | compile error | different names or parameters |
| `f(5L)` with `f(int)` and `f(double)` | ambiguous | add an overload, or cast |
| Repeating the default argument in the `.cpp` | redefinition error | only in the header |
| Default argument in the middle | compile error | defaults go on the right |
| Template definition in a `.cpp` | undefined reference | put it in the header |
| `largest(1, 2.5)` with one `T` | deduction fails | two types, or `largest<double>` |
| Returning `T` with two type parameters | loses the fraction | `auto` |
| `template <typename T>` written once above two functions | the second has no `T` | repeat it for each |
| `template <typename T, U>` | compile error | `typename` before each |
| Expecting `constexpr` to guarantee compile-time | it may run at runtime | assign to a `constexpr` variable |
| Passing a variable as a non-type argument: `f<x>()` | not a constant | `constexpr` variable |
| Naming your own function `max` with `using namespace std` | clashes with `std::max` | no using-directive |

---

## 13. Key Takeaways

- Overloads must differ in the **number or types** of parameters. Return type doesn't count.
- Matching goes **exact → promotion → numeric conversion → user-defined**, and a tie at any step is an error.
- `= delete` forbids a call.
- Default arguments go on the right, and in the declaration callers see.
- A **function template** is a pattern. The compiler **instantiates** a real function for every type used.
- `T` is normally **deduced**, and deduction does no conversions.
- Two type parameters and an `auto` return handle mixed types.
- **Non-type** parameters are compile-time values.
- **Template definitions belong in headers.**
- **`constexpr` functions** can run at compile-time when asked, and otherwise behave normally.

---

## 14. Glossary

| Term | Definition |
|---|---|
| **Abbreviated function template** | One written with `auto` parameters (C++20) |
| **Ambiguous match** | Two or more overloads match equally well |
| **`constexpr` function** | One that can be called in a constant expression |
| **Default argument** | A value used when the caller leaves one out |
| **Deleted function** | One marked `= delete`: choosing it is an error |
| **Function instance** | A function generated from a template |
| **Function overloading** | Several functions with one name and different parameters |
| **Function template** | A pattern for generating functions |
| **Generic programming** | Writing code that works for many types |
| **Instantiation** | Generating a function from a template |
| **Name mangling** | Encoding the signature into the compiled name |
| **Non-type template parameter** | A template parameter that's a value |
| **Overload resolution** | Choosing which overload a call means |
| **Signature** | The parts of a function used to tell overloads apart |
| **Template argument** | The actual type or value supplied: `int` in `max<int>` |
| **Template argument deduction** | Working out template arguments from the call |
| **Type template parameter** | A template parameter that stands for a type |

---

## 15. Questions to Test Your Understanding

1. Valid overloads, or not?
   (a) `int f(int);` and `int f(double);`
   (b) `int f(int);` and `double f(int);`
   (c) `void f(int x);` and `void f(int y);`
   (d) `void f(int);` and `void f(int, int);`
   (e) `using Age = int; void f(int);` and `void f(Age);`

   <details>
   <summary>Answer</summary>

   (a) **Yes.** (b) **No**: only the return type differs. (c) **Not overloads**: the same function declared twice. (d) **Yes.** (e) **Not overloads**: `Age` is `int`.

   </details>

2. With `void f(int)` and `void f(double)`, what does each call do? (a) `f('x')` (b) `f(2.5f)` (c) `f(true)` (d) `f(3u)`

   <details>
   <summary>Answer</summary>

   (a) `f(int)`: `char` promotes to `int`. (b) `f(double)`: `float` promotes to `double`. (c) `f(int)`: `bool` promotes to `int`. (d) **Ambiguous**: `unsigned int` reaches either only by numeric conversion.

   </details>

3. With only `void g(double)` and `void g(long long)`, is `g(5)` ambiguous? `long long` seems much closer to `int`.

   <details>
   <summary>Answer</summary>

   **Ambiguous.** Neither is an exact match, and `int` isn't promoted to either (promotion only leads *to* `int` or `double` from smaller types). Both are numeric conversions, in the same step, and there's no idea of "closer".

   </details>

4. Which of these are legal? (a) `void f(int a = 1, int b);` (b) `void f(int a, int b = 2);` (c) `void f(int a { 1 });`

   <details>
   <summary>Answer</summary>

   Only (b). In (a), `b` needs a default because `a` has one. In (c), a default must use `=`.

   </details>

5. How many functions does the compiler generate here?

   ```cpp
   #include <iostream>

   template <typename T>
   T twice(T x) { return x + x; }

   int main()
   {
       std::cout << twice(2) << twice(3) << twice(1.5) << twice<double>(4) << '\n';
       return 0;
   }
   ```

   <details>
   <summary>Answer</summary>

   **Two**: `twice<int>` (used twice) and `twice<double>` (used twice). It prints `4638`: 4, 6, 3 and 8.

   </details>

6. `int max(int, int)` and `template <typename T> T max(T, T)` both exist. Which is called by `max(1, 2)`, `max<>(1, 2)` and `max(1.0, 2.0)`?

   <details>
   <summary>Answer</summary>

   `max(1, 2)`: the **ordinary function**, which wins a tie. `max<>(1, 2)`: the **template**, because `<>` considers only templates. `max(1.0, 2.0)`: the **template**, as `max<double>`, since that's an exact match and the ordinary one needs a conversion.

   </details>

7. You move a template's body into `util.cpp`, leaving a declaration in `util.h`, and get "undefined reference to `int twice<int>(int)`". Explain it to a classmate.

   <details>
   <summary>Answer</summary>

   The compiler builds a function from a template only when it sees **both** the body and a use of it with a certain type, **in the same file**. `main.cpp` has the use without the body. `util.cpp` has the body without the use. Neither makes `twice<int>`, so the linker can't find it. Put the body back in the header.

   </details>

8. Write a template `subtract` for two values of possibly different types, so that `subtract(5, 2.5)` gives 2.5. Then write it the short C++20 way.

   <details>
   <summary>Answer</summary>

   ```cpp
   template <typename T, typename U>
   auto subtract(T x, U y)
   {
       return x - y;
   }
   ```

   ```cpp
   auto subtract(auto x, auto y)
   {
       return x - y;
   }
   ```

   With `T` as the return type, `subtract(5, 2.5)` would return an `int`, 2.

   </details>

9. When is this evaluated, compile-time or runtime? `constexpr int square(int x) { return x * x; }` called as (a) `constexpr int a { square(4) };` (b) `int b { square(4) };` (c) `int n { 4 }; int c { square(n) };`

   <details>
   <summary>Answer</summary>

   (a) **Compile-time**, required. (b) **Either**: the compiler decides. (c) **Runtime** as far as the language is concerned, since `n` isn't a constant expression.

   </details>

10. Overload or template? (a) `print` that shows a `bool` as yes/no and an `int` as a number (b) swapping two values of any type (c) the smaller of two values

    <details>
    <summary>Answer</summary>

    (a) **Overloads**: the code differs for each type. (b) and (c) **Templates**: the logic is the same for all types. (The library has them already: `std::swap` and `std::min`.)

    </details>

11. Why does `factorial<n>()` fail when `n` comes from `std::cin`?

    <details>
    <summary>Answer</summary>

    Template arguments are used **while compiling**, to generate the function. The user's number exists only at runtime. Use an ordinary function with a parameter: `factorial(n)`.

    </details>

---

## 16. Practice Ideas for Your Own Files

1. Write `add` as overloads for `int` and `double`, call it with a `char`, a `float` and a `long`, and predict each result before you compile.
2. The chapter quiz: a one-type `add` template, then `mult` with the second parameter always an `int`, then `sub` with two types.
3. Put `largest.h` from the [Week 2 build](../Weekly%20Practice%20Builds/week2_guessing_game/largest.h) together. Then move the body to a `.cpp`, read the linker error, and move it back.
4. Make your `isPrime` or `isLeapYear` `constexpr`, and test it with `static_assert`.

---

## 17. Where This Goes Next

- **[Chapter 2](../Chapter%202/Chapter%202%20-%20Functions%20and%20Files%20-%20Study%20Guide.md)** and **[Chapter 7](../Chapter%207/Chapter%207%20-%20Scope,%20Duration,%20and%20Linkage%20-%20Study%20Guide.md)**: the one definition rule and `inline`, which §10 depends on.
- **[Chapter 10](../Chapter%2010/Chapter%2010%20-%20Type%20Conversion,%20Aliases,%20and%20Deduction%20-%20Study%20Guide.md)**: promotions and conversions.
- **[Chapter 12](../Chapter%2012/Chapter%2012%20-%20References%20and%20Pointers%20-%20Study%20Guide.md)**: next. `T` parameters copy their arguments, and `const T&` avoids that.
- **[Chapter 13](../Chapter%2013/Chapter%2013%20-%20Enums%20and%20Structs%20-%20Study%20Guide.md)**: class templates, the same idea for types.
- **[Chapter 14](../Chapter%2014/Chapter%2014%20-%20Introduction%20to%20Classes%20-%20Study%20Guide.md)**: overloaded constructors, and `= delete` for copying.
- **[Week 2 build](../Weekly%20Practice%20Builds/week2_guessing_game/main.cpp)**: `largest(3, 7)` and `largest(2.5, 1.5)` from one template.

---

*End of Chapter 11. Overloading lets one name cover several functions, and the compiler picks the best match or refuses if it can't. Templates let one definition cover many types, and the compiler writes the functions for you, as long as it can see the whole definition. A `constexpr` function covers one more case: the same code running while you compile or while the program runs.*
