# LearnCpp: Modern C++
## Chapter 5 — Constants and Strings
**Source:** [learncpp.com, Chapter 5](https://www.learncpp.com/#Chapter5), lessons 5.1 to 5.9 and the chapter quiz
**In the plan:** Friday, January 1, Week 1, together with [Chapter 6](../Chapter%206/Chapter%206%20-%20Operators%20-%20Study%20Guide.md). Lesson 5.4 is marked *skim* ([Learning Plan](../Learning%20Plan.md))

---

**Two topics share this chapter.** The first is values that don't change, and who needs to know them when. The second is text: `std::string`, which owns its characters, and `std::string_view`, which only looks at someone else's.

| § | Topic | Lessons |
|---|---|---|
| **§1–§3** | `const`, literals, magic numbers, number systems | 5.1–5.3 |
| **§4–§6** | **Compile-time**: optimization, constant expressions, `constexpr` | 5.4–5.6 |
| **§7** | **`std::string`** | 5.7 |
| **§8–§9** | **`std::string_view`**, and how it goes wrong | 5.8–5.9 |

**The defaults to take away:**

| You need | Use |
|---|---|
| A constant whose value is known when you compile | `constexpr` |
| A constant whose value is known only when the program runs | `const` |
| A string you own or change | `std::string` |
| A function parameter that only reads a string | `std::string_view` |
| A named text constant | `constexpr std::string_view` |

**The idea to spend time on is owner versus viewer (§9).** It's the first time in C++ that you can hold something that refers to an object which no longer exists. The same bug comes back with references and pointers in [Chapter 12](../Chapter%2012/Chapter%2012%20-%20References%20and%20Pointers%20-%20Study%20Guide.md).

**About this guide.** Written in its own words with its own examples. Programs were compiled with g++ 13.2 (`-std=c++20 -Wall -Wextra`), and the outputs shown are real. Points beyond the lessons are marked *(context)*.

---

## 1. Constant Variables (lesson 5.1)

### 1.1 `const`

A **constant** is a value that can't change while the program runs. A **named constant** has an identifier, and a **literal** (`5`) doesn't.

```cpp
const double gravity { 9.8 };
const int sidesInSquare { 4 };
```

Two rules: a `const` variable **must be initialized**, and it **can't be assigned to afterwards**.

```cpp
// does not compile: no initializer
const double gravity;
```

```cpp
// does not compile: assignment to a const variable
int main()
{
    const double gravity { 9.8 };
    gravity = 9.9;
    return 0;
}
```

**The initializer doesn't have to be a constant itself:**

```cpp
// input: 17
#include <iostream>

int main()
{
    std::cout << "Age: ";
    int input {};
    std::cin >> input;

    const int age { input };       // fixed from here on, whatever was typed
    std::cout << age << '\n';
    return 0;
}
```

**Put `const` before the type.** `int const x` means the same (called "east const") and is less common. `const` is part of the type: `gravity` is a `const double`. It's a **type qualifier**. The only other one is `volatile`, which you'll almost never need.

**Naming:** the same as other variables. You'll also see `kGravity` and `GRAVITY` in other people's code. All caps is best left for macros.

### 1.2 Where to use it

**Make variables constant whenever you can.** The value can't be changed by accident, the compiler can optimize better, and the reader has one less thing to track.

**Two exceptions:**

- **Value parameters.** `void f(const int x)` only stops the function changing its own copy. The caller doesn't care.
- **Return by value.** `const int f()` is ignored for simple types and gets in the way for others.

### 1.3 Constants, not macros

| | `#define GRAVITY 9.8` | `constexpr double gravity { 9.8 };` |
|---|---|---|
| **Scope** | from that line to the end of the file, ignoring braces | normal scope rules |
| **Type** | none | `double` |
| **In the debugger** | the name is gone | visible |
| **Can break unrelated code** | yes: any matching word is replaced | no |

**There's no reason to use a macro for a constant.** To share constants between files, see lesson 7.10.

---

## 2. Literals (lesson 5.2)

### 2.1 Every literal has a type

| Literal | Type |
|---|---|
| `5` | `int` |
| `5.0` | `double` |
| `true` | `bool` |
| `'a'` | `char` |
| `"Hello"` | `const char[6]`, a C-style string |

**Suffixes change it:**

| Suffix | Type | Example |
|---|---|---|
| `f` | `float` | `4.1f` |
| `u` | `unsigned int` | `5u` |
| `L` | `long` | `5L`. Use a capital: `5l` looks like `51` |
| `LL` | `long long` | `5LL` |
| `s` | `std::string` | `"Hi"s` (§7.6) |
| `sv` | `std::string_view` | `"Hi"sv` (§8.4) |

**You rarely need suffixes for integers.** `f` is the one that matters: `float f { 4.1 };` converts from a `double`, and `4.1f` is already the right type.

### 2.2 C-style string literals

`"Hello, world!"` is 13 characters and has type `const char[14]`. The extra one is an invisible **null terminator**, `'\0'`, which marks the end.

**Two facts to keep for §9:** a C-style string literal is `const`, and it **exists for the whole program**. Most other values made from literals last only to the end of the expression.

### 2.3 Magic numbers

A **magic number** is a literal whose meaning is unclear, or which might need to change:

```cpp
// Bad: what's 30? Are the two 30s related?
int maxStudentsBad(int classrooms) { return classrooms * 30; }
void setMaxNameLengthBad() { int limit { 30 }; }
```

```cpp
// Good: named, so each has a meaning and one place to change it
constexpr int maxStudentsPerClass { 30 };
constexpr int maxNameLength { 30 };

int maxStudents(int classrooms) { return classrooms * maxStudentsPerClass; }
```

**Not every literal is magic.** Starting a counter at `0`, adding `1`, and well-known conversions like `km * 1000` are fine.

**In the Week 1 build**, 1.609344 deserves a name. The header's comment tells you what it is.

---

## 3. Numeral Systems (lesson 5.3)

| System | Base | Digits | Prefix | 12 looks like |
|---|---|---|---|---|
| **Decimal** | 10 | 0–9 | none | `12` |
| **Binary** | 2 | 0–1 | `0b` | `0b1100` |
| **Hexadecimal** | 16 | 0–9, A–F | `0x` | `0xC` |
| **Octal** | 8 | 0–7 | `0` | `014` |

⚠️ **Don't start a decimal number with 0.** `012` is octal, so it equals 10. Apart from that you can ignore octal.

**One hex digit is exactly four bits**, so hex is a compact way to write binary. Two hex digits are one byte:

```
0011 1010 0111 1111   binary
  3    A    7    F    hexadecimal → 0x3A7F
```

**Digit separators:** since C++14, `'` can group digits: `1'000'000`, `0b1011'0010`. The compiler ignores it. It can't be the first thing.

**Printing:**

```cpp
#include <bitset>
#include <iostream>

int main()
{
    int x { 12 };
    std::cout << x << ' ' << std::hex << x << ' ' << std::oct << x << '\n';
    std::cout << std::dec << x << '\n';            // sticky, so switch back

    std::cout << std::bitset<8>{ 0b1100'0101 } << '\n';   // 8 = number of bits to show
    return 0;
}
```

```text
12 c 14
12
11000101
```

In C++20 there's also `std::format("{:b}", 12)` from `<format>`, and in C++23 `std::println("{:b}", 12)` from `<print>`.

---

## 4. The As-If Rule and Compile-Time Optimization (lesson 5.4, skim)

**Optimization** is making a program faster or smaller. Some you do by hand, with better algorithms. The compiler's **optimizer** does the small-scale part for you, which frees you to write readable code.

**The as-if rule:** the compiler may change your program any way it likes, **as long as the observable behavior is the same**.

Three things it does, on `int x { 3 + 4 }; std::cout << x;`:

| Technique | Effect |
|---|---|
| **Constant folding** | `3 + 4` becomes `7` |
| **Constant propagation** | `std::cout << x` becomes `std::cout << 7` |
| **Dead code elimination** | `x` isn't used any more, so it's removed ("optimized out") |

**What to remember:**

- Work done while compiling doesn't have to be done while running.
- **`const` helps the optimizer**, because it knows the value can't change.
- It's why release builds are hard to debug: your variables may not exist.

**Two terms for the next sections:** a **compile-time constant** has a value known when compiling, and a **runtime constant** has one that isn't known until the program runs.

---

## 5. Constant Expressions (lesson 5.5)

### 5.1 The idea

A **constant expression** is one where **every part can be evaluated at compile-time**. Some places in C++ require one: the initializer of a `constexpr` variable, `static_assert`, the length of a `std::array`, a `case` label.

**Benefits of compile-time work:** a faster program, errors reported while building, and **no undefined behavior**: the compiler must reject it when it evaluates it.

### 5.2 What counts

| Allowed | Not allowed |
|---|---|
| Literals | Non-`const` variables |
| Most operators on constant expressions | `const` variables with a runtime initializer |
| `const` **integral** variables with a constant initializer | **`const double`**, even with a constant initializer |
| `constexpr` variables | Function parameters |
| Calls to `constexpr` functions with constant arguments | Calls to ordinary functions |
| | `new`, `delete`, `throw`, input and output |

**The strange line is `const double`.** `const int a { 5 };` can be used in a constant expression and `const double b { 1.2 };` can't. That's history, not logic. **`constexpr` works for both**, which is one reason to use it.

```cpp
int getNumber()
{
    return 5;
}

void examples()
{
    int a { 5 };                  // a isn't constant
    const int b { 5 };            // b is a constant expression: const, integral, constant initializer
    const double c { 5.0 };       // c isn't: const but not integral
    const int d { a * 2 };        // d isn't: a isn't
    const int e { b * 2 };        // e is
    const int f { getNumber() };  // f isn't: ordinary function call
    constexpr double g { 5.0 };   // g is
}
```

### 5.3 When does it actually happen at compile-time?

| Situation | Evaluated at compile-time? |
|---|---|
| Not a constant expression, values not known | never |
| Not a constant expression, but the compiler can work it out | possibly |
| Constant expression, in a place that doesn't need one: `int y { 3 + 4 };` | probably |
| Constant expression, in a place that needs one: `constexpr int z { 3 + 4 };` | **always** |

---

## 6. `constexpr` Variables (lesson 5.6)

With `const` alone, you can't tell at a glance whether the value is known at compile-time. **`constexpr` guarantees it**, and the compiler checks:

```cpp
// input: 20
#include <iostream>

int main()
{
    constexpr double gravity { 9.8 };         // fine: literal
    constexpr int sum { 4 + 5 };              // fine
    constexpr int more { sum + 1 };           // fine: sum is constexpr

    int age {};
    std::cin >> age;
    const int myAge { age };                  // const, because it's only known now

    std::cout << gravity << ' ' << more << ' ' << myAge << '\n';
    return 0;
}
```

```text
9.8 10 20
```

```cpp
// does not compile: age isn't known at compile-time
int main()
{
    int age { 20 };
    constexpr int myAge { age };
    return 0;
}
```

| | `const` | `constexpr` |
|---|---|---|
| **Means** | can't change after initialization | value is known at compile-time (and so can't change) |
| **Initializer** | anything | a constant expression |
| **A `constexpr` variable is also `const`** | | yes |

**The rule:** initializer is a constant expression → **`constexpr`**. Otherwise → **`const`**.

**Function parameters can be `const` but not `constexpr`**, because arguments arrive at runtime.

**`constexpr` functions**, briefly: put `constexpr` on a function and it *can* run at compile-time when given constant arguments. It's still an ordinary function for ordinary arguments. The plan covers these in lesson F.1, on January 7.

---

## 7. `std::string` (lesson 5.7)

### 7.1 Basics

C-style string *variables* are awkward and unsafe. C++ has `std::string`, in `<string>`:

```cpp
#include <iostream>
#include <string>

int main()
{
    std::string name { "Alex" };
    std::cout << "Hi " << name << '\n';

    name = "Jason";                    // longer: it grows as needed
    name = name + " Lee";              // + joins strings
    std::cout << name << " has " << name.length() << " characters\n";

    std::string empty {};              // ""
    std::cout << '[' << empty << "]\n";
    return 0;
}
```

```text
Hi Alex
Jason Lee has 9 characters
[]
```

A `std::string` **manages its own memory**, and asks for more while running if it needs it. That's convenient, and it's why it's slow to copy.

`"45"` is text, not the number 45.

### 7.2 Reading text

⚠️ **`std::cin >> name` stops at the first space.** For `John Doe` it reads `John` and leaves `Doe` for the next input. To read a whole line:

```cpp
std::string name {};
std::getline(std::cin >> std::ws, name);
```

**What `std::ws` is for.** After an earlier `std::cin >> choice`, the Enter key's `'\n'` is still waiting. `std::getline` would see it, think the line is empty, and return straight away. `std::ws` skips leading whitespace first.

```cpp
// input: 2\nAda Lovelace
#include <iostream>
#include <string>

int main()
{
    int choice {};
    std::cin >> choice;                          // leaves '\n' behind

    std::string name {};
    std::getline(std::cin >> std::ws, name);     // skips it, then reads the line

    std::cout << name << " picked " << choice << '\n';
    return 0;
}
```

```text
Ada Lovelace picked 2
```

| | Skips leading whitespace | Stops at |
|---|---|---|
| `std::cin >> s` | yes | the next whitespace, and leaves it |
| `std::getline(std::cin, s)` | **no** | the newline, and removes it |
| `std::getline(std::cin >> std::ws, s)` | yes | the newline, and removes it |

**Use the third form, every time.** `std::ws` isn't remembered between calls.

### 7.3 Length

`name.length()` is a **member function**: a function belonging to the object, called with a dot. The count doesn't include the hidden null terminator.

It returns an **unsigned** type, so putting it into an `int` needs a cast (Chapter 4 §6.3):

```cpp
std::string name { "Alex" };
int length { static_cast<int>(name.length()) };
```

*(In C++20, `std::ssize(name)` gives a signed length.)*

### 7.4 Copies are expensive

**Initializing a `std::string` copies the characters.** So:

- **Don't pass `std::string` by value.** Use a `std::string_view` parameter (§8), or `const std::string&` (Chapter 12).
- **Returning a local `std::string` by value is fine.** It's handed over without a costly copy.

```cpp
std::string makeGreeting(std::string_view name)
{
    std::string result { "Hello, " };
    result += name;                // += appends
    return result;                 // fine: returning a local by value
}
```

### 7.5 `constexpr std::string`? No

It isn't supported before C++20, and works only in narrow cases after. For a text constant, use `constexpr std::string_view`.

### 7.6 The `s` suffix

`"Hello"` is a C-style string. `"Hello"s` is a `std::string`. It needs `using namespace std::string_literals;`, one of the few using-directives that's all right inside a function. You won't need it often.

---

## 8. `std::string_view` (lesson 5.8)

### 8.1 The problem

```cpp
void printString(std::string s)      // copies the text just to print it
{
    std::cout << s << '\n';
}
```

Copying a string only to read it is wasted work.

### 8.2 The solution

A **`std::string_view`** (C++17, `<string_view>`) gives **read-only access to a string that already exists**. No copy:

```cpp
#include <iostream>
#include <string>
#include <string_view>

void printText(std::string_view text)    // accepts any kind of string
{
    std::cout << text << '\n';
}

int main()
{
    std::string s { "a std::string" };
    std::string_view sv { "a view" };

    printText("a C-style string");
    printText(s);
    printText(sv);
    return 0;
}
```

```text
a C-style string
a std::string
a view
```

**Use it for any function parameter that only reads a string.** Every weekly build does: see `printResult(double value, std::string_view unit)` in [io.h](../Weekly%20Practice%20Builds/week1_unit_converter/io.h).

### 8.3 Going back to `std::string`

A view doesn't turn into a `std::string` on its own, because that makes a copy and C++ wants you to notice:

```cpp
// does not compile: no implicit conversion from string_view to string
#include <string>
#include <string_view>

void takesString(std::string s) { }

int main()
{
    std::string_view sv { "Hi" };
    takesString(sv);
    return 0;
}
```

Say it explicitly: `std::string s { sv };` or `static_cast<std::string>(sv)`.

### 8.4 More details

- **Assignment changes what it looks at.** `sv = "John";` makes `sv` view different text. The old text isn't modified.
- **`"Hi"sv`** is a string view literal. It needs `using namespace std::string_view_literals;`.
- **It works as a constant:** `constexpr std::string_view appName { "MyCalc" };` is the best way to name a piece of text.

---

## 9. Owners and Viewers (lesson 5.9)

### 9.1 The model

| | `std::string` | `std::string_view` |
|---|---|---|
| **Role** | **owner** | **viewer** |
| **Has its own copy** | yes | no |
| **Costs to create** | a copy | almost nothing |
| **Can change the text** | yes | no |
| **If the original changes or is destroyed** | unaffected | **broken** |
| **Responsible for cleaning up** | yes | no |

An owner has a photocopy of the document. A viewer is reading the original over someone's shoulder. It's quick, until they walk away with it.

**A view is only valid while the string it views exists and hasn't been modified.** After that it's **dangling** or **invalidated**, and using it is **undefined behavior**.

### 9.2 Three ways to break it

**1. The owner is destroyed first:**

```cpp
// undefined behavior: s is gone when sv is used
#include <iostream>
#include <string>
#include <string_view>

int main()
{
    std::string_view sv {};
    {
        std::string s { "Hello, world!" };
        sv = s;
    }                               // s destroyed here
    std::cout << sv << '\n';        // sv is dangling
    return 0;
}
```

**2. The owner is a temporary:**

```cpp
// undefined behavior: the returned string dies at the semicolon
#include <iostream>
#include <string>
#include <string_view>

std::string getName()
{
    return "Alexander the Great";
}

int main()
{
    std::string_view name { getName() };
    std::cout << name << '\n';
    return 0;
}
```

Fix: `std::string name { getName() };`. Someone has to own it. The `"text"s` literal has the same problem, because it makes a temporary `std::string`.

**3. The owner is modified:**

```cpp
// undefined behavior: s may have moved its characters
#include <iostream>
#include <string>
#include <string_view>

int main()
{
    std::string s { "Hello" };
    std::string_view sv { s };
    s = "A completely different and longer string";
    std::cout << sv << '\n';
    return 0;
}
```

Fix: assign again after the change, `sv = s;`. That **revalidates** the view.

⚠️ **The output might look right.** The old characters are often still in memory. It's undefined all the same.

### 9.3 Why parameters are safe

When you call `printText(s)`, `s` exists until the call is over, so the view can't outlive it. Even a temporary argument lasts until the end of the full expression. **That's why "use it for parameters" is safe advice and "use it for variables" needs care.**

### 9.4 Returning a view

| Returning a view of | Safe? |
|---|---|
| a C-style string literal | **yes**: literals last the whole program |
| a `std::string_view` parameter | yes, while the caller's argument lives |
| a local `std::string` | **no**: it's destroyed as the function ends |

```cpp
#include <iostream>
#include <string_view>

std::string_view boolName(bool b)
{
    if (b)
        return "true";          // literal: fine
    return "false";
}

int main()
{
    std::cout << boolName(true) << ' ' << boolName(false) << '\n';
    return 0;
}
```

```text
true false
```

### 9.5 Shrinking a view

A view is a window on the text, and you can move its edges. The text doesn't change:

```cpp
#include <iostream>
#include <string_view>

int main()
{
    std::string_view fruit { "Peach" };
    fruit.remove_prefix(1);                // drop 1 from the front
    std::cout << fruit << '\n';
    fruit.remove_suffix(2);                // drop 2 from the back
    std::cout << fruit << '\n';
    fruit = "Peach";                       // the only way to widen it again
    std::cout << fruit << '\n';
    return 0;
}
```

```text
each
ea
Peach
```

So a view can show a **substring** with no copy. It also means **a view isn't always null-terminated**. If you need that, make a `std::string` from it.

### 9.6 Which one do I use?

| Situation | Choose |
|---|---|
| Variable you'll change, or that holds user input | `std::string` |
| Variable that stores a function's returned `std::string` | `std::string` |
| Named text constant | `constexpr std::string_view` |
| Parameter that only reads | `std::string_view` |
| Parameter that changes the caller's string | `std::string&` (lesson 12.5) |
| Return a string you built in the function | `std::string` |
| Return a string literal | `std::string_view` |

**Still unsure? Use `std::string`.** Slower is better than undefined.

---

## 10. Common Mistakes

| Mistake | Result | Fix |
|---|---|---|
| `const int x;` | compile error | initialize it |
| `constexpr int x { userInput };` | compile error | `const` |
| `const double` where a constant expression is needed | compile error | `constexpr double` |
| `int year { 010 };` | 8: it's octal | no leading 0 |
| Printing after `std::hex` and forgetting | later numbers in hex | `std::dec` |
| `std::cin >> fullName` | gets the first word only | `std::getline(std::cin >> std::ws, fullName)` |
| `std::getline(std::cin, s)` after `std::cin >> n` | empty string | add `>> std::ws` |
| `int n { s.length() };` | narrowing error or warning | `static_cast<int>(...)` |
| Passing `std::string` by value to print it | needless copy | `std::string_view` |
| `std::string_view v { functionReturningString() };` | dangling | `std::string` |
| Changing a string while holding a view of it | invalidated view | reassign the view |
| `"a" + "b"` | compile error: both are C-style | make one a `std::string` |
| `#include <string>` left out | works, until it doesn't | include what you use |

---

## 11. Key Takeaways

- `const` means it can't change. `constexpr` means the value is **known at compile-time**.
- Use `constexpr` when the initializer is a constant expression, and `const` when it isn't.
- Don't put `const` on value parameters or on return-by-value types.
- Prefer named constants to magic numbers, and constants to macros.
- Literals have types. `5.0` is a `double`, `5.0f` a `float`, `"text"` a C-style string.
- `0b` binary, `0x` hex, a leading `0` octal. `'` separates digits.
- `std::string` **owns** its text. Copying it is expensive.
- Read lines with `std::getline(std::cin >> std::ws, s)`.
- `length()` is unsigned.
- `std::string_view` **views** someone else's text. Ideal for read-only parameters.
- **A view must not outlive the string it views, and it breaks if that string is modified.** String literals last for the whole program, so views of those are always safe.

---

## 12. Glossary

| Term | Definition |
|---|---|
| **As-if rule** | The compiler can change anything that doesn't alter observable behavior |
| **C-style string** | An array of `char` ending in a null terminator |
| **Compile-time constant** | A constant whose value is known when compiling |
| **Constant expression** | An expression whose every part can be evaluated at compile-time |
| **Constant folding** | Replacing an expression of literals with its result |
| **`const`** | Qualifier: value can't change after initialization |
| **`constexpr`** | Must be a compile-time constant |
| **Dangling view** | A view of a string that has been destroyed |
| **Hexadecimal** | Base 16 |
| **Invalidated view** | A view of a string that has since been modified |
| **Literal** | A value written directly in the code |
| **Literal suffix** | Letters after a literal that set its type |
| **Magic number** | An unexplained literal |
| **Member function** | A function belonging to an object: `s.length()` |
| **Named constant** | A constant with an identifier |
| **Null terminator** | The `'\0'` that ends a C-style string |
| **Optimizer** | The part of the compiler that improves performance |
| **Owner / viewer** | Has and manages its own data / only refers to someone else's |
| **Runtime constant** | A constant whose value is known only when running |
| **Type qualifier** | `const` or `volatile` |

---

## 13. Questions to Test Your Understanding

1. `const` or `constexpr`? (a) days in a week (b) today's date (c) the user's name, typed in and never changed (d) `width * 2` where `width` is `constexpr`

   <details>
   <summary>Answer</summary>

   (a) `constexpr` (b) `const`: known only at runtime (c) `const` (d) `constexpr`

   </details>

2. For each, is the *variable* usable in a constant expression?

   ```cpp
   int getValue() { return 3; }

   void f()
   {
       const int a { 7 };
       const double b { 7.0 };
       constexpr double c { 7.0 };
       int d { 7 };
       const int e { a + 1 };
       const int g { getValue() };
   }
   ```

   <details>
   <summary>Answer</summary>

   - `a` **yes**: `const` integral with a constant initializer
   - `b` **no**: `const` but not integral
   - `c` **yes**: `constexpr`
   - `d` **no**: not constant
   - `e` **yes**: `a + 1` is a constant expression and `e` is a `const int`
   - `g` **no**: `getValue` isn't a `constexpr` function

   </details>

3. Why is `constexpr double gravity { 9.8 };` better than `#define gravity 9.8`? Give three reasons.

   <details>
   <summary>Answer</summary>

   It obeys scope, it has a type, and the debugger can show it. And a macro replaces that word everywhere in the file, so a later `void fall(double gravity)` turns into `void fall(double 9.8)` and won't compile.

   </details>

4. The user types `3`, Enter, `Grace Hopper`, Enter. What does each version put in `name`?

   ```cpp
   int n {};
   std::string name {};
   std::cin >> n;
   std::cin >> name;                          // A
   // or: std::getline(std::cin, name);              B
   // or: std::getline(std::cin >> std::ws, name);   C
   ```

   <details>
   <summary>Answer</summary>

   - **A:** `Grace`. `>>` stops at the space.
   - **B:** an **empty string**. The newline after `3` is still in the buffer.
   - **C:** `Grace Hopper`.

   </details>

5. Write each number in the other two systems: decimal 32, binary `1010 1111`, hex `0x1F`.

   <details>
   <summary>Answer</summary>

   - 32 = `0b10'0000` = `0x20`
   - `0b1010'1111` = `0xAF` = 175 (10 × 16 + 15)
   - `0x1F` = `0b1'1111` = 31

   </details>

6. Find the bug, and explain why it may look fine:

   ```cpp
   std::string readName();

   void greet()
   {
       std::string_view name { readName() };
       std::cout << "Hello, " << name << '\n';
   }
   ```

   <details>
   <summary>Answer</summary>

   `readName()` returns a **temporary** `std::string`, destroyed at the end of the line that creates `name`. The view is dangling, and printing it is undefined behavior. It may look fine because the characters often haven't been overwritten yet. Fix: `std::string name { readName() };`.

   </details>

7. Which of these are safe? (a) returning a `std::string_view` of a string literal (b) returning a `std::string_view` of a local `std::string` (c) a `std::string_view` parameter given a temporary `std::string`

   <details>
   <summary>Answer</summary>

   (a) **Safe**: literals last for the whole program. (b) **Not safe**: the local is destroyed when the function ends. (c) **Safe** inside the function: the temporary lives until the end of the full expression containing the call.

   </details>

8. Why does `std::string_view` not convert to `std::string` automatically, when the other direction works?

   <details>
   <summary>Answer</summary>

   Making a `std::string` copies the characters, which is expensive, and the point of a view is to avoid copies. C++ makes you write it so it isn't an accident. Making a view from a string costs almost nothing.

   </details>

9. What does this print?

   ```cpp
   #include <iostream>
   #include <string>
   #include <string_view>

   int main()
   {
       std::string a { "red" };
       std::string b { a };
       std::string_view v { "red" };
       a = "blue";
       v = b;
       b += "der";
       v = b;
       std::cout << a << ' ' << b << ' ' << v << '\n';
       return 0;
   }
   ```

   <details>
   <summary>Answer</summary>

   **`blue redder redder`**. `b` is its own copy, so changing `a` doesn't affect it. Changing `b` may invalidate `v`, but `v = b;` revalidates it before it's used.

   </details>

10. What's the value of `sizeof("Hi!")`, and why not 3?

    <details>
    <summary>Answer</summary>

    **4.** Three characters and the hidden null terminator. Its type is `const char[4]`.

    </details>

11. Improve this function in three ways:

    ```cpp
    const int countLetters(const std::string text)
    {
        return static_cast<int>(text.length());
    }
    ```

    <details>
    <summary>Answer</summary>

    ```cpp
    int countLetters(std::string_view text)
    {
        return static_cast<int>(text.length());
    }
    ```

    The `const` on a value return type does nothing. The `const` on a value parameter tells the caller nothing. And `std::string` by value copies the text just to count it. (The name could improve too: `length()` counts every character, not only letters.)

    </details>

---

## 14. Practice Ideas for Your Own Files

1. Ask for a full name and an age, and print the age plus the number of characters in the name. Watch the signed/unsigned conversion.
2. The quiz's age program: read two names and ages, and print who's older. Give the reading a function that takes a number and returns a `std::string`, and one for printing that takes `std::string_view` parameters.
3. Go through your Chapter 1–4 files. Replace every magic number with a `constexpr`, and mark everything that never changes `const`.
4. Write each of §9.2's three broken programs, run them, then fix them. Note which ones *looked* right.

---

## 15. Where This Goes Next

- **[Chapter 4](../Chapter%204/Chapter%204%20-%20Fundamental%20Data%20Types%20-%20Study%20Guide.md)**: `char`, `std::size_t` and why `length()` needs a cast.
- **[Chapter 6](../Chapter%206/Chapter%206%20-%20Operators%20-%20Study%20Guide.md)**: same day in the plan.
- **[Chapter 7](../Chapter%207/Chapter%207%20-%20Scope,%20Duration,%20and%20Linkage%20-%20Study%20Guide.md)**: sharing `constexpr` constants across files with `inline` (lesson 7.10).
- **[Chapter 11](../Chapter%2011/Chapter%2011%20-%20Function%20Overloading%20and%20Function%20Templates%20-%20Study%20Guide.md)**: includes `constexpr` functions (lesson F.1).
- **[Chapter 12](../Chapter%2012/Chapter%2012%20-%20References%20and%20Pointers%20-%20Study%20Guide.md)**: dangling references and pointers, which are §9 with more ways to go wrong.
- **[Week 1 build](../Weekly%20Practice%20Builds/week1_unit_converter/distance.h)**: a `constexpr` for kilometres per mile, and `std::string_view` for the units.

---

*End of Chapter 5. Make things constant by default: `constexpr` when the compiler can know the value, `const` when only the running program can. For text, `std::string` owns and `std::string_view` looks. Views make excellent parameters because the caller's string is guaranteed to outlast the call, and risky variables because nothing else guarantees it.*
