# LearnCpp: Modern C++
## Chapter 4 — Fundamental Data Types
**Source:** [learncpp.com, Chapter 4](https://www.learncpp.com/#Chapter4), lessons 4.1 to 4.12 and the chapter quiz
**In the plan:** Thursday, December 31, Week 1 ([Learning Plan](../Learning%20Plan.md))

---

**Memory is only bits. A type is what gives them meaning.** The same eight bits can be the number 97, the letter `a`, or part of something bigger, and the type decides which. It also fixes how much the variable can hold, how exact it is, and what goes wrong at the edges.

| § | Topic | Lessons |
|---|---|---|
| **§1–§3** | What types are, `void`, and how big things are | 4.1–4.3 |
| **§4–§6** | **Integers**: signed, unsigned, fixed-width, `std::size_t` | 4.4–4.6 |
| **§7–§8** | **Floating point**: notation, range, precision, rounding error | 4.7–4.8 |
| **§9–§10** | **`bool` and `if`** | 4.9–4.10 |
| **§11–§12** | **`char`**, and converting between types | 4.11–4.12 |

**The short version, if you want defaults to use now:**

| You need | Use |
|---|---|
| A whole number | `int` |
| A whole number over about 2 billion | `long long` or `std::int64_t` |
| A number with a fraction | `double` |
| Yes or no | `bool` |
| One character | `char` |
| Text | `std::string` (Chapter 5) |
| Money | whole cents in an integer, not a `double` (§8.4) |

**Four traps carry most of the value in this chapter:** integer division drops the fraction (§4.4), unsigned numbers wrap around (§5.2), floating point numbers usually aren't exact (§8.4), and an `if` without braces controls one statement (§10.2).

**About this guide.** Written in its own words with its own examples. Programs were compiled with g++ 13.2 (`-std=c++20 -Wall -Wextra`) on Windows, and the outputs shown are real. Points beyond the lessons are marked *(context)*.

---

## 1. Fundamental Data Types (lesson 4.1)

### 1.1 Memory

| Term | Meaning |
|---|---|
| **Bit** | One binary digit, 0 or 1. The smallest unit of memory |
| **Byte** | 8 bits (on every machine you'll use). The smallest unit with its own **address** |
| **Memory address** | The number identifying one byte |
| **Data type** | Tells the compiler how to interpret the bits |

### 1.2 The list

| Category | Types | Holds |
|---|---|---|
| **Floating point** | `float`, `double`, `long double` | numbers with a fraction |
| **Integral: Boolean** | `bool` | `true` or `false` |
| **Integral: character** | `char`, `wchar_t`, `char8_t`, `char16_t`, `char32_t` | a character |
| **Integral: integer** | `short`, `int`, `long`, `long long` | whole numbers |
| **Null pointer** | `std::nullptr_t` | a null pointer (Chapter 12) |
| **Void** | `void` | nothing |

**Integer or integral?** *Integral* means "like an integer". `bool` and `char` are integral types because they're *stored* as integers, though they don't act like numbers when printed.

**`std::string` isn't on the list.** It's a class type from the standard library (Chapter 5).

**The `_t` suffix**, as in `nullptr_t` or `size_t`, just means "type". It's a naming habit, and not every type has it.

---

## 2. Void (lesson 4.2)

**`void` means "no type".** It's an **incomplete type**: the compiler knows of it, but not how much memory it would take. So you can't make a variable of it:

```cpp
// does not compile: a variable can't have type void
void value;
```

Uses: a function that **returns nothing**, `void print(int x)`. In old code you'll see `int getValue(void)` for "no parameters". That's C style. In C++, write `int getValue()`.

---

## 3. Object Sizes and `sizeof` (lesson 4.3)

### 3.1 Bits limit values

**`n` bits can hold 2ⁿ different values.** One byte holds 2⁸ = 256. Two bytes hold 65,536. Every limit in this chapter comes from that.

### 3.2 Sizes aren't fixed by the language

C++ promises only a **minimum** size:

| Type | Minimum | Typical | On your machine: MinGW g++ | On your machine: Cygwin g++ |
|---|---|---|---|---|
| `bool` | 1 | 1 | 1 | 1 |
| `char` | 1 (exactly) | 1 | 1 | 1 |
| `short` | 2 | 2 | 2 | 2 |
| `int` | 2 | 4 | 4 | 4 |
| `long` | 4 | 4 or 8 | **4** | **8** |
| `long long` | 8 | 8 | 8 | 8 |
| `float` | 4 | 4 | 4 | 4 |
| `double` | 8 | 8 | 8 | 8 |
| `long double` | 8 | 8, 12 or 16 | 16 | 16 |

**You have a live example of the problem.** Your PC has two g++ compilers installed. VS Code's build task uses Cygwin's, where `long` is 8 bytes. Typing `g++` in Git Bash finds the MinGW one, where it's 4, as in Visual Studio. The same source can behave differently in each. **Avoid `long`**: use `int`, or a fixed-width type (§6) when size matters.

### 3.3 `sizeof`

`sizeof` is an **operator** that gives the size of a type or variable, in bytes:

```cpp
#include <iostream>

int main()
{
    int x {};
    std::cout << "int:    " << sizeof(int) << " bytes\n";
    std::cout << "x:      " << sizeof(x) << " bytes\n";
    std::cout << "double: " << sizeof(double) << " bytes\n";
    return 0;
}
```

```text
int:    4 bytes
x:      4 bytes
double: 8 bytes
```

**Don't pick types to save memory.** A few bytes don't matter, and a smaller type isn't necessarily faster: CPUs are often quickest with 32-bit or 64-bit values. Fundamental types are all cheap to copy.

---

## 4. Signed Integers (lesson 4.4)

### 4.1 Defining them

```cpp
short s {};        // not "short int"
int i {};
long l {};         // not "long int"
long long ll {};   // not "long long int"
```

Integers are **signed** by default: they can be negative. You don't need the word `signed`.

### 4.2 Ranges

An `n`-bit signed integer holds **−(2ⁿ⁻¹) to 2ⁿ⁻¹ − 1**. One bit's worth of values goes to the sign, and zero uses up a place on the positive side, which is why the positive end is one short.

| Bits | Range |
|---|---|
| 8 | −128 to 127 |
| 16 | −32,768 to 32,767 |
| 32 | −2,147,483,648 to 2,147,483,647 (about ±2.1 billion) |
| 64 | about ±9.2 quintillion (9.2 × 10¹⁸) |

### 4.3 Overflow

**Overflow** is trying to produce a value outside the type's range. **For signed integers it's undefined behavior.**

```cpp
// undefined behavior: signed overflow
#include <iostream>

int main()
{
    int x { 2'147'483'647 };     // the largest 32-bit int
    x = x + 1;
    std::cout << x << '\n';      // often -2147483648, never guaranteed
    return 0;
}
```

**Prevent it by choosing a type with room to spare.** If there's any doubt, go bigger. (The `'` marks are digit separators, lesson 5.3. The compiler ignores them.)

### 4.4 Integer division

⚠️ **Dividing two integers gives an integer. The fraction is dropped, not rounded.**

```cpp
#include <iostream>

int main()
{
    std::cout << 20 / 4 << '\n';
    std::cout << 8 / 5 << '\n';        // 1.6 becomes 1
    std::cout << -13 / 5 << '\n';      // -2.6 becomes -2: toward zero
    std::cout << 1 / 2 * 10 << '\n';   // 0 * 10
    return 0;
}
```

```text
5
1
-2
0
```

**To keep the fraction, make at least one side floating point**: `8.0 / 5` is `1.6`.

**You'll meet this on Saturday.** In the Week 1 temperature converter, `(f - 32) * (5 / 9)` is always 0, because `5 / 9` is computed as integers. Write `5.0 / 9.0`.

---

## 5. Unsigned Integers, and Why to Avoid Them (lesson 4.5)

### 5.1 What they are

An **unsigned** integer holds no negative numbers. An `n`-bit one ranges from **0 to 2ⁿ − 1**. A 32-bit `unsigned int` reaches 4,294,967,295, double a signed `int`'s maximum.

### 5.2 They wrap around

Unsigned arithmetic doesn't overflow in the undefined sense. It **wraps around**, like a car's odometer:

```cpp
#include <cstdint>
#include <iostream>

int main()
{
    std::uint16_t x { 65'535 };       // the largest 16-bit unsigned value
    x = x + 1;
    std::cout << x << '\n';           // wraps to the bottom

    unsigned int a { 3 };
    unsigned int b { 5 };
    std::cout << a - b << '\n';       // -2 can't be stored
    return 0;
}
```

```text
0
4294967294
```

### 5.3 Mixing signed and unsigned

When an operation has one of each (`int` and `unsigned int`), **the signed one is converted to unsigned**:

```cpp
// warns: comparison of integer expressions of different signedness
#include <iostream>

int main()
{
    int s { -1 };
    unsigned int u { 1 };

    if (s < u)
        std::cout << "-1 is less than 1\n";
    else
        std::cout << "-1 is NOT less than 1\n";
    return 0;
}
```

```text
-1 is NOT less than 1
```

`-1` became 4,294,967,295. The same thing happens to a negative argument passed to an unsigned parameter.

### 5.4 The advice

**Use signed integers for quantities, even ones that can't be negative.** Subtracting two of them gives a sensible answer, and a negative result is an obvious sign of a bug. Wrapping hides it. **Never mix signed and unsigned.**

**Unsigned is fine for** bit manipulation (Chapter O), code that needs wrap-around on purpose (some cryptography and random number generators), and when you can't avoid it: **the standard library uses unsigned for sizes and lengths** (§6.3).

---

## 6. Fixed-Width Integers and `std::size_t` (lesson 4.6)

### 6.1 Known sizes

`<cstdint>` has types with guaranteed sizes:

| Type | Size | Range |
|---|---|---|
| `std::int8_t` / `std::uint8_t` | 1 byte | −128 to 127 / 0 to 255 |
| `std::int16_t` / `std::uint16_t` | 2 bytes | ±32 thousand / 0 to 65,535 |
| `std::int32_t` / `std::uint32_t` | 4 bytes | ±2.1 billion / 0 to 4.29 billion |
| `std::int64_t` / `std::uint64_t` | 8 bytes | ±9.2 × 10¹⁸ / 0 to 1.8 × 10¹⁹ |

They're **aliases**: other names for existing types that happen to have the right size.

⚠️ **The 8-bit ones usually act like `char`.** They're normally aliases for `signed char` and `unsigned char`:

```cpp
#include <cstdint>
#include <iostream>

int main()
{
    std::int8_t x { 65 };
    std::cout << x << '\n';                      // prints a letter
    std::cout << static_cast<int>(x) << '\n';    // prints the number
    return 0;
}
```

```text
A
65
```

Input has the same problem: typing `35` stores the character `'3'`, which is 51, and leaves the `5` behind.

**There are "fast" and "least" versions too**, such as `std::int_fast32_t`. **Avoid them.** Their real sizes vary by platform, so programs can behave differently.

### 6.2 Which integer type to use

1. **`int`** when the size doesn't matter: the value fits in a 2-byte integer, or you're happy to assume 4 bytes, as nearly everyone does.
2. **`std::int#_t`** when you need a guaranteed range.
3. **`std::uint#_t`** only for bit manipulation or deliberate wrapping.

**Avoid** `short` and `long` (use the fixed-width ones), the fast and least types, and compiler-specific types.

### 6.3 `std::size_t`

`std::size_t` (in `<cstddef>`) is the **unsigned** type the language uses for sizes. `sizeof` returns it. So do the library's lengths, such as `std::string::length()`. It's usually 8 bytes on a 64-bit system.

You'll meet it as warnings about signed and unsigned comparisons once you use strings and arrays. For now, know what it is.

---

## 7. Scientific Notation (lesson 4.7)

**A short way to write very big and very small numbers:** `significand × 10^exponent`. In C++, `e` stands for "times 10 to the power of".

| Ordinary | C++ |
|---|---|
| 1,200,000 | `1.2e6` |
| 0.00012 | `1.2e-4` |
| 5.9722 × 10²⁴ | `5.9722e24` |

**To convert,** move the point until one non-zero digit is to its left. Moving left makes the exponent positive, moving right makes it negative.

**Significant digits** are the ones in the significand. More of them means more precision. `3.14` has 3 and `3.14159` has 6.

**Trailing zeros:** after a decimal point, keep them (`34.50` is `3.450e1`, 4 digits), because someone chose to write them. On a whole number, assume they aren't significant (`146000` is `1.46e5`, 3 digits) unless you know otherwise.

**Why it matters in C++:** floating point types store a limited number of **significant digits**, wherever the decimal point is. That's §8.

---

## 8. Floating Point Numbers (lesson 4.8)

### 8.1 The types

| Type | Size | Precision (significant digits) | Range, about |
|---|---|---|---|
| `float` | 4 bytes | 6–9, typically 7 | ±3.4 × 10³⁸ |
| `double` | 8 bytes | 15–18, typically 16 | ±1.8 × 10³⁰⁸ |
| `long double` | 8–16 bytes | varies | varies by compiler. **Avoid** |

**Prefer `double`.** `float`'s precision runs out quickly. Use `float` only when you have a huge number of values and memory really counts.

**Write literals that match the type:**

```cpp
int x { 5 };        // int
double y { 5.0 };   // double: the .0 makes it one
float z { 5.0f };   // float: needs the f suffix
```

`5.0` on its own is a `double`.

### 8.2 How `cout` prints them

By default `cout` shows **6 significant digits**, drops a zero fraction, and switches to scientific notation for big or tiny numbers:

```cpp
#include <iomanip>
#include <iostream>

int main()
{
    std::cout << 5.0 << '\n';
    std::cout << 9.87654321 << '\n';
    std::cout << 9876543.21 << '\n';

    std::cout << std::setprecision(17);       // show up to 17 digits from now on
    std::cout << 9876543.21f << '\n';         // float: 7 digits are good
    std::cout << 10.0 / 3.0 << '\n';          // double: 16 are good
    return 0;
}
```

```text
5
9.87654
9.87654e+06
9876543
3.3333333333333335
```

`std::setprecision` is an **output manipulator**, from `<iomanip>`. It's **sticky**: it stays set until you change it. It changes only what's shown, not what's stored.

*(Context: for a fixed number of decimal places, combine it with `std::fixed`: `std::cout << std::fixed << std::setprecision(2) << 3.14159;` prints `3.14`. Handy for prices.)*

### 8.3 Precision is digits, not decimal places

```cpp
#include <iomanip>
#include <iostream>

int main()
{
    float f { 123456789.0f };             // 9 digits into a type good for about 7
    std::cout << std::setprecision(9) << f << '\n';
    return 0;
}
```

```text
123456792
```

The number has no fraction at all and it's still wrong. This is **rounding error**: the value needed more digits than the type has, so the nearest storable one is used.

### 8.4 Most decimals aren't exact

⚠️ **0.1 can't be stored exactly in binary**, for the same reason 1/3 can't be written exactly in decimal:

```cpp
#include <iomanip>
#include <iostream>

int main()
{
    std::cout << std::setprecision(17);
    std::cout << 0.1 << '\n';

    double d { 0.1 + 0.1 + 0.1 + 0.1 + 0.1 + 0.1 + 0.1 + 0.1 + 0.1 + 0.1 };
    std::cout << d << '\n';                       // ten times 0.1

    std::cout << std::boolalpha << (d == 1.0) << '\n';
    return 0;
}
```

```text
0.10000000000000001
0.99999999999999989
false
```

- **Rounding errors are normal.** They happen all the time.
- **They grow** as you do more arithmetic.
- **Don't compare floating point values with `==`.** Lesson 6.7 shows what to do.
- **Don't use them for money.** Store cents in an integer, which is what the [Week 3 bank account](../Weekly%20Practice%20Builds/week3_bank_account/bank_account.h) does, and its comment asks you why.

### 8.5 Inf and NaN

With the usual IEEE 754 format, dividing by `0.0` gives special values: `inf`, `-inf`, or `nan` ("not a number", from `0.0 / 0.0`). **Avoid dividing by zero anyway.** For *integers* it's undefined behavior, and usually a crash.

---

## 9. Boolean Values (lesson 4.9)

```cpp
#include <iostream>

int main()
{
    bool ready { true };
    bool done {};                         // false
    std::cout << ready << ' ' << done << ' ' << !ready << '\n';

    std::cout << std::boolalpha;          // print words from now on
    std::cout << ready << ' ' << done << '\n';

    std::cout << std::noboolalpha << ready << '\n';
    return 0;
}
```

```text
1 0 0
true false
1
```

- `true` is stored as 1 and `false` as 0. **They print as numbers** unless you use `std::boolalpha`.
- **`!`** means "not": it flips the value.
- **Converting an integer to `bool`:** 0 becomes `false`, anything else `true`. With braces only 0 and 1 are allowed: `bool b { 4 };` is a narrowing error, and `bool b = 4;` gives `true`.
- **Input:** `std::cin >> b` accepts only `0` or `1`. Typing `true` fails and gives `false`. With `std::cin >> std::boolalpha` it accepts `true` and `false` instead, in lowercase only.

**Functions that answer a question return `bool`**, and are named to read like one: `isEqual`, `hasPermission`.

```cpp
bool isEqual(int x, int y)
{
    return x == y;             // == already produces a bool
}
```

---

## 10. Introduction to `if` Statements (lesson 4.10)

### 10.1 The forms

```cpp
// input: -3
#include <iostream>

int main()
{
    int x {};
    std::cin >> x;

    if (x > 0)
        std::cout << "positive\n";
    else if (x < 0)
        std::cout << "negative\n";
    else
        std::cout << "zero\n";
    return 0;
}
```

```text
negative
```

The conditions are tried **in order**, and only the first true branch runs. The part in parentheses is the **condition**, an expression that gives a `bool`.

**Comparisons:** `==`, `!=`, `<`, `>`, `<=`, `>=`.

### 10.2 One statement only

⚠️ **Without braces, an `if` controls exactly one statement.** Indentation means nothing to the compiler:

```cpp
// warns: misleading indentation
#include <iostream>

int main()
{
    bool raining { false };
    if (raining)
        std::cout << "Take an umbrella\n";
        std::cout << "And boots\n";         // not part of the if!
    return 0;
}
```

```text
And boots
```

Use braces for more than one. Many people always use them, and lesson 8.2 recommends it:

```cpp
bool raining { false };
if (raining)
{
    std::cout << "Take an umbrella\n";
    std::cout << "And boots\n";
}
```

### 10.3 Non-Boolean conditions

`if (x)` means **"if x is not zero"**. So `if (x = 0)` is legal, and it's a well-known bug: it *assigns* 0 and is then always false. You meant `==`. Compilers warn about it.

### 10.4 Two patterns

**Early return.** A `return` that isn't the last statement. Handle a case and leave:

```cpp
int absolute(int x)
{
    if (x < 0)
        return -x;     // done for negatives
    return x;          // only reached when x >= 0
}
```

**Return the condition itself:**

```cpp
// Long-winded
bool isTallEnoughLong(double height)
{
    if (height >= 140.0)
        return true;
    else
        return false;
}

// Same thing
bool isTallEnough(double height)
{
    return height >= 140.0;
}
```

If you ever write `if (condition) return true; else return false;`, write `return condition;`.

---

## 11. Chars (lesson 4.11)

### 11.1 Characters are small numbers

A `char` stores an integer that's shown as a character, using **ASCII**:

| Character | Code | Worth knowing |
|---|---|---|
| `'\n'` | 10 | newline |
| `' '` | 32 | space |
| `'0'` to `'9'` | 48 to 57 | in order |
| `'A'` to `'Z'` | 65 to 90 | in order |
| `'a'` to `'z'` | 97 to 122 | each is 32 above its capital |

⚠️ **`'5'` is not `5`.**

```cpp
#include <iostream>

int main()
{
    char letter { 'a' };                   // preferred. { 97 } means the same
    char digit { '5' };                    // the character, code 53

    std::cout << letter << ' ' << static_cast<int>(letter) << '\n';
    std::cout << digit << ' ' << static_cast<int>(digit) << '\n';
    std::cout << digit - '0' << '\n';      // turns a digit character into its number
    return 0;
}
```

```text
a 97
5 53
5
```

*(The `- '0'` trick is context. It works because digit codes are consecutive.)*

### 11.2 Input

`std::cin >> ch` **takes one character** and leaves the rest for next time. Type `abcd` and `ch` gets `a`. It also **skips whitespace**. To read a space or a newline, use `std::cin.get(ch)`:

```cpp
// input: a b
#include <iostream>

int main()
{
    char first {};
    char second {};
    std::cin.get(first);
    std::cin.get(second);
    std::cout << '[' << first << "][" << second << "]\n";
    return 0;
}
```

```text
[a][ ]
```

**A `char` is always 1 byte.** Whether plain `char` is signed or unsigned depends on the compiler, so don't use it for arithmetic.

### 11.3 Escape sequences

| Sequence | Meaning |
|---|---|
| `\n` | newline |
| `\t` | tab |
| `\"` | double quote |
| `\'` | single quote |
| `\\` | one backslash |
| `\0` | the null character (ends C-style strings, Chapter 5) |

```cpp
#include <iostream>

int main()
{
    std::cout << "She said \"hi\"\n";
    std::cout << "C:\\Users\\me\n";       // Windows paths need doubled backslashes
    return 0;
}
```

```text
She said "hi"
C:\Users\me
```

### 11.4 Single or double quotes

- **Single** quotes: exactly one `char`, `'t'`, `'\n'`.
- **Double** quotes: text of any length, `"text"`.

⚠️ **Multicharacter literals** such as `'56'` or `'/n'` compile, with an implementation-defined number as the result. Never use them.

**The other character types** (`char8_t`, `char16_t`, `char32_t`) are for Unicode. Avoid `wchar_t` except with the Windows API.

---

## 12. Type Conversion and `static_cast` (lesson 4.12)

### 12.1 Implicit conversion

The compiler converts between types when it has to:

```cpp
#include <iostream>

void print(double x)
{
    std::cout << x << '\n';
}

int main()
{
    print(5);          // the int 5 becomes the double 5.0
    return 0;
}
```

```text
5
```

(It prints `5` because `cout` drops a zero fraction.)

**A conversion makes a new value. The original is never changed.**

| | Safe | Unsafe |
|---|---|---|
| **Example** | `char` to `int`, `int` to `double` | `double` to `int`, `int` to `char` |
| **The value** | always survives | can change |
| **The compiler** | silent | may warn, and **refuses inside `{ }`** |

### 12.2 Explicit conversion

When you do want the unsafe one, say so:

```cpp
#include <iostream>

int main()
{
    double average { 5.7 };
    int whole { static_cast<int>(average) };    // drops the fraction: 5
    std::cout << whole << ' ' << average << '\n';

    char ch { 'a' };
    std::cout << static_cast<int>(ch) << '\n';

    int total { 7 };
    int count { 2 };
    std::cout << static_cast<double>(total) / count << '\n';   // real division
    return 0;
}
```

```text
5 5.7
97
3.5
```

**`static_cast<newType>(expression)`** returns the converted value. It tells the reader and the compiler that you meant it, so there's no warning. **It isn't a safety check**: the fraction is lost all the same.

**The angle brackets `<>`** hold a type. You'll see that pattern all over C++.

**Signed to unsigned and back:** `static_cast` does that too. A value the target can't represent **wraps around** (for unsigned to signed, that's guaranteed since C++20). `static_cast<unsigned int>(-1)` is 4,294,967,295.

---

## 13. Common Mistakes

| Mistake | Result | Fix |
|---|---|---|
| `5 / 9 * x` | always 0 | `5.0 / 9.0 * x` |
| `double avg { total / count };` with ints | the fraction is lost *before* it's stored | cast one operand first |
| `float x { 3.14 };` | conversion from double, less precise | `3.14f`, or use `double` |
| `if (x = 5)` | assigns, always true | `==` |
| No braces around two statements | the second always runs | braces |
| `if (d == 0.3)` on doubles | often false | compare with a tolerance (lesson 6.7) |
| Counting down with an unsigned variable | wraps past 0 to a huge number | signed |
| Printing `std::uint8_t` | prints a character | cast to `int` |
| `char c { 5 };` meaning the digit | an unprintable character | `'5'` |
| Assuming `long` is 8 bytes | breaks on Windows compilers | `std::int64_t` |
| `;` after `if (x > 0)` | the `if` controls nothing | remove it |

---

## 14. Key Takeaways

- A type tells the compiler how to interpret bits. `n` bits hold 2ⁿ values.
- C++ guarantees only minimum sizes. `sizeof` reports the real one.
- Use `int` by default, fixed-width types when the range must be guaranteed, `double` for fractions.
- **Signed overflow is undefined. Unsigned wraps.**
- Don't use unsigned for quantities, and don't mix it with signed.
- **Integer division truncates** toward zero.
- Floating point precision is a number of **significant digits**. Most decimal fractions are stored approximately, so errors are normal.
- `bool` prints as 1 or 0 unless you use `std::boolalpha`.
- `if` controls one statement, or one block.
- `return condition;` beats returning `true` and `false` from an `if`.
- `char` is a small integer shown as a character. `'5'` is 53.
- `static_cast<T>(x)` makes a conversion explicit and leaves `x` alone.

---

## 15. Glossary

| Term | Definition |
|---|---|
| **ASCII** | The code that maps numbers 0–127 to characters |
| **Bit / byte** | One binary digit / eight of them |
| **Boolean** | A true or false value |
| **Condition** | The expression an `if` tests |
| **Early return** | A `return` before the end of a function |
| **Escape sequence** | A backslash code for a special character |
| **Explicit conversion** | One you ask for, with `static_cast` |
| **Fixed-width integer** | An integer type with a guaranteed size |
| **Floating point** | Types for numbers with a fraction |
| **Fundamental type** | A type built into the language |
| **Implicit conversion** | One the compiler does for you |
| **Incomplete type** | Declared but not fully defined, such as `void` |
| **Integer division** | Division of two integers, dropping the fraction |
| **Integral type** | `bool`, character types and integers |
| **Overflow** | Producing a value outside a type's range |
| **Precision** | How many significant digits are reliable |
| **Range** | The set of values a type can hold |
| **Rounding error** | The difference caused by limited precision |
| **Signed / unsigned** | Can / can't hold negative numbers |
| **Significant digits** | The digits that carry a number's precision |
| **`std::size_t`** | The unsigned type used for sizes |
| **`static_cast`** | The operator for explicit conversions |
| **Wrap around** | Unsigned values continuing from the other end |

---

## 16. Questions to Test Your Understanding

1. What's the range of a 5-bit signed integer, and of a 5-bit unsigned one?

   <details>
   <summary>Answer</summary>

   5 bits give 2⁵ = 32 values. **Signed: −16 to 15. Unsigned: 0 to 31.**

   </details>

2. Evaluate: (a) `13 / 5` (b) `-13 / 5` (c) `13.0 / 5` (d) `1 / 3 + 1 / 3 + 1 / 3`

   <details>
   <summary>Answer</summary>

   (a) **2** (b) **−2**, toward zero (c) **2.6** (d) **0**: each `1 / 3` is 0.

   </details>

3. Pick a type for each: (a) a user's age (b) whether to check for updates (c) pi (d) the number of times you've blinked in your life (e) a menu option chosen by letter (f) a bank balance (g) the number of bytes in a file

   <details>
   <summary>Answer</summary>

   (a) `int` (b) `bool` (c) `double` (d) `std::int32_t` or bigger: it's in the hundreds of millions, so it needs a guaranteed range (e) `char` (f) whole cents in `long long` or `std::int64_t` (g) `std::int64_t`: files go over 2 GB. (The library would use an unsigned type here.)

   </details>

4. What does this print, and why?

   ```cpp
   unsigned int items { 2 };
   std::cout << items - 3 << '\n';
   ```

   <details>
   <summary>Answer</summary>

   **4294967295** (with a 32-bit `unsigned int`). The result is unsigned, −1 can't be represented, so it wraps to the largest value.

   </details>

5. Why does `double average { sum / count };` give 3 when `sum` is 7 and `count` is 2, both `int`? Fix it.

   <details>
   <summary>Answer</summary>

   `sum / count` is evaluated first, as integers, giving 3. Only then is it converted to 3.0. The variable's type comes too late to matter. Fix: `static_cast<double>(sum) / count`.

   Casting the result, `static_cast<double>(sum / count)`, doesn't help, for the same reason.

   </details>

6. A `float` and a `double` are both set to 123456789 (`123456789.0f` and `123456789.0`). Which one is stored exactly, and why?

   <details>
   <summary>Answer</summary>

   The **`double`**. The number has 9 significant digits. `double` is good for at least 15. `float` is only guaranteed 6 and typically manages about 7, so it stores the nearest value it can, 123456792.

   </details>

7. What's printed?

   ```cpp
   #include <iostream>

   int main()
   {
       int x { 0 };
       if (x)
           std::cout << "A";
           std::cout << "B";
       if (x == 0)
           std::cout << "C";
       else
           std::cout << "D";
       std::cout << '\n';
       return 0;
   }
   ```

   <details>
   <summary>Answer</summary>

   **`BC`**. `x` is 0, so `if (x)` is false and `A` is skipped. `B` isn't part of the `if`, whatever the indentation suggests. `x == 0` is true, so `C`.

   </details>

8. Shorten this:

   ```cpp
   bool canVote(int age)
   {
       if (age >= 18)
           return true;
       else
           return false;
   }
   ```

   <details>
   <summary>Answer</summary>

   ```cpp
   bool canVote(int age)
   {
       return age >= 18;
   }
   ```

   </details>

9. A user types `7x` when asked for a `char`, then the program asks for another `char`. What does each variable get?

   <details>
   <summary>Answer</summary>

   The first gets **`'7'`**, the character with code 55, not the number 7. The `x` stays in the buffer, so the second gets **`'x'`** without waiting.

   </details>

10. Write a `static_cast` expression for each: (a) the code of `'Q'` (b) the letter after `'c'` (c) `9.99` without its fraction

    <details>
    <summary>Answer</summary>

    - (a) `static_cast<int>('Q')`, which is 81
    - (b) `static_cast<char>('c' + 1)`: `'c' + 1` is an `int`, 100, and the cast makes it `'d'`
    - (c) `static_cast<int>(9.99)`, which is **9**, not 10

    </details>

11. Why does the language prefer to leave signed overflow undefined while unsigned overflow wraps? You don't need the historical reason, only what it means for your code.

    <details>
    <summary>Answer</summary>

    For your code: **unsigned** results are always predictable, so wrap-around can be used on purpose, but an accidental wrap gives a believable wrong number. **Signed** overflow must never happen, because no result is guaranteed and the compiler may assume it can't occur. In both cases, choose a type big enough that you don't reach the edge.

    </details>

12. Write `bool isPrime(int x)` for single-digit `x`, using only `if` and `return`.

    <details>
    <summary>Answer</summary>

    ```cpp
    bool isPrime(int x)
    {
        if (x == 2)
            return true;
        if (x == 3)
            return true;
        if (x == 5)
            return true;
        if (x == 7)
            return true;
        return false;
    }
    ```

    Each early return handles one prime, and anything left isn't prime. In Chapter 6 it becomes one line with `||`.

    </details>

---

## 17. Practice Ideas for Your Own Files

1. Print `sizeof` for every fundamental type. Run it with both of your compilers (VS Code's build button, and `g++` in Git Bash) and compare `long`.
2. The chapter quiz's calculator: read two `double`s and a `char` operator (`+ - * /`), print the result, or nothing for an unknown operator.
3. The falling ball: ask for a tower's height, print the ball's height after 0 to 5 seconds. Distance fallen is `9.8 * t * t / 2`. Stop at the ground: no negative heights.
4. Print `0.1 + 0.2` with `std::setprecision(17)`. Then try `0.5 + 0.25`, and work out why that one is exact.

---

## 18. Where This Goes Next

- **[Chapter 1](../Chapter%201/Chapter%201%20-%20C++%20Basics%20-%20Study%20Guide.md)**: §4.3's narrowing error and §5.4's input table both make more sense now.
- **[Chapter 5](../Chapter%205/Chapter%205%20-%20Constants%20and%20Strings%20-%20Study%20Guide.md)**: naming fixed values like 9.8, and `std::string` for text.
- **[Chapter 6](../Chapter%206/Chapter%206%20-%20Operators%20-%20Study%20Guide.md)**: comparing floating point values properly, and `&&`, `||`, `!`.
- **[Chapter 8](../Chapter%208/Chapter%208%20-%20Control%20Flow%20-%20Study%20Guide.md)**: the rest of `if`, plus `switch` and loops.
- **[Chapter 10](../Chapter%2010/Chapter%2010%20-%20Type%20Conversion,%20Aliases,%20and%20Deduction%20-%20Study%20Guide.md)**: the full rules for implicit conversion, including why signed turns into unsigned.
- **[Week 1 build](../Weekly%20Practice%20Builds/week1_unit_converter/temperature.h)**: `double` throughout, and `5.0 / 9.0`.

---

*End of Chapter 4. A type decides what a pattern of bits means, how much it can hold and what happens at the limits. `int` and `double` cover most needs. Integer division drops fractions, signed overflow is undefined, unsigned wraps, and decimals are approximations. `bool` and `if` let a program choose, `char` is a number that prints as a letter, and `static_cast` says out loud that you know a conversion can lose something.*
