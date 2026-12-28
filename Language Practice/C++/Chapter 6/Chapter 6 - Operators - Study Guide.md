# LearnCpp: Modern C++
## Chapter 6 — Operators
**Source:** [learncpp.com, Chapter 6](https://www.learncpp.com/#Chapter6), lessons 6.1 to 6.8 and the chapter quiz
**In the plan:** Friday, January 1, Week 1, together with [Chapter 5](../Chapter%205/Chapter%205%20-%20Constants%20and%20Strings%20-%20Study%20Guide.md) ([Learning Plan](../Learning%20Plan.md))

---

**You already know most of these symbols from math.** What's new is where C++ differs: which operator goes first when several are mixed, what order the operands are worked out in (mostly not defined), and which operators change something.

| § | Topic | Lessons |
|---|---|---|
| **§1** | Precedence, associativity, and order of evaluation | 6.1 |
| **§2–§3** | Arithmetic, remainder, powers | 6.2–6.3 |
| **§4–§5** | `++` and `--`, side effects, the comma operator | 6.4–6.5 |
| **§6** | The conditional operator `?:` | 6.6 |
| **§7–§8** | Comparing and combining conditions | 6.7–6.8 |

**Four rules prevent nearly every operator bug:**

1. **Use parentheses** when mixing different kinds of operator.
2. **Don't change a variable and use it again in the same statement.**
3. **Don't use `==` on calculated floating point values.**
4. **Write each comparison in full**: `x == 0 || x == 1`, never `x == 0 || 1`.

**About this guide.** Written in its own words with its own examples. Programs were compiled with g++ 13.2 (`-std=c++20 -Wall -Wextra`), and the outputs shown are real. Points beyond the lessons are marked *(context)*.

---

## 1. Precedence and Associativity (lesson 6.1)

### 1.1 How an expression is grouped

- **Precedence** decides which *different* operators grab their operands first. `*` beats `+`, so `4 + 2 * 3` means `4 + (2 * 3)`.
- **Associativity** settles ties between operators at the *same* level. Subtraction goes left to right: `7 - 4 - 1` means `(7 - 4) - 1`. Assignment goes right to left: `x = y = 5` means `x = (y = 5)`.

### 1.2 The part of the table you need

Highest first:

| Level | Operators | Groups |
|---|---|---|
| 1 | `::` | left to right |
| 2 | `f()` `a.b` `x++` `x--` `static_cast<>()` | left to right |
| 3 | `-x` `+x` `++x` `--x` `!x` `sizeof` | right to left |
| 5 | `*` `/` `%` | left to right |
| 6 | `+` `-` | left to right |
| 7 | `<<` `>>` | left to right |
| 9 | `<` `<=` `>` `>=` | left to right |
| 10 | `==` `!=` | left to right |
| 14 | `&&` | left to right |
| 15 | `\|\|` | left to right |
| 16 | `?:` `=` `+=` `-=` and the rest, `throw` | right to left |
| 17 | `,` | left to right |

(Numbers follow the lesson's table. The missing levels are bitwise, member-pointer and `<=>`.)

**Don't memorize it.** Know that arithmetic beats `<<`, which beats comparison, which beats `&&`, which beats `||`, which beats `=`. For the rest, add parentheses.

**Two consequences you'll run into:**

```cpp
#include <iostream>

int main()
{
    int x { 3 };
    std::cout << x + 1 << '\n';          // fine: + is above <<
    std::cout << (x == 3) << '\n';       // parentheses needed: == is below <<
    return 0;
}
```

```text
4
1
```

### 1.3 When to add parentheses

```cpp
int a { 1 };
int b { 2 };
int c { 3 };
bool p { true };
bool q { false };

int x { a + b + c };                    // same operator: none needed
int y { a + (b * c) };                  // mixed: helps, though not required
bool r { (a < b) && (p || q) };         // mixed logic: definitely
x = a + b;                              // one assignment: none needed on the right
```

### 1.4 Precedence is not order of evaluation

⚠️ **This is the subtle one.** Precedence decides how things are *grouped*. It says nothing about which **operand is worked out first**. In `f() + g() * h()`, the multiplication happens before the addition, but the compiler may call the three functions in any order. **The same is true of function arguments.**

```cpp
// input: 1 2 3
#include <iostream>

int getValue()
{
    int x {};
    std::cin >> x;
    return x;
}

void show(int x, int y, int z)
{
    std::cout << x + (y * z) << '\n';
}

int main()
{
    int a { getValue() };          // separate statements: the order is guaranteed
    int b { getValue() };
    int c { getValue() };
    show(a, b, c);                 // 1 + 2 * 3
    return 0;
}
```

```text
7
```

Written as `show(getValue(), getValue(), getValue())`, the same input could give **7 or 5**. Clang usually evaluates arguments left to right (1, 2, 3) and GCC right to left (3, 2, 1, so 3 + 2 × 1). Both are allowed.

**If the order matters, use separate statements.**

---

## 2. Arithmetic Operators (lesson 6.2)

| Operator | Meaning | Note |
|---|---|---|
| `-x` | negate | unary |
| `+x` | the value of `x` | rarely useful |
| `x + y` `x - y` `x * y` | as in math | watch for overflow |
| `x / y` | division | **integer or floating point, depending on the operands** |
| `x % y` | remainder | integers only |

### 2.1 Two kinds of division

| Operands | Division | `7 / 4` |
|---|---|---|
| both integers | integer, fraction dropped | `7 / 4` is **1** |
| at least one floating point | floating point | `7.0 / 4` is **1.75** |

With two `int` variables, cast one: `static_cast<double>(x) / y`.

### 2.2 Dividing by zero

- **Integer division by 0: undefined behavior**, and usually a crash.
- **Floating point division by 0.0: implementation-defined**, normally `inf` or `nan`.

Check before dividing when the divisor comes from the user or a calculation.

### 2.3 Arithmetic assignment

`x += 4` is `x = x + 4`. Likewise `-=`, `*=`, `/=`, `%=`.

⚠️ **The right side is evaluated as a whole first**: `x *= 2 + 3` is `x = x * (2 + 3)`.

**Modifying operators** change an operand: all the assignment operators, plus `++` and `--`. Everything else gives you a new value and leaves its operands alone. So `x + 1;` on its own does nothing.

---

## 3. Remainder and Exponentiation (lesson 6.3)

### 3.1 `%`

`x % y` is what's left after integer division. `7 % 4` is 3. **If `x % y` is 0, then `x` is divisible by `y`.**

- `2 % 4` is `2`: 4 goes in zero times, all of it is left.
- `x % 0` is undefined behavior.

**Typical uses:** even or odd, every *n*th item, the last digit (`x % 10`), and wrapping a counter round (`(hour + 1) % 24`).

### 3.2 Negative numbers

**The result takes the sign of the left operand:** `-6 % 4` is `-2`, and `6 % -4` is `2`. Hence this bug:

```cpp
#include <iostream>

bool isOddWrong(int x) { return (x % 2) == 1; }     // -5 % 2 is -1, not 1
bool isOdd(int x)      { return (x % 2) != 0; }

int main()
{
    std::cout << isOddWrong(-5) << ' ' << isOdd(-5) << '\n';
    return 0;
}
```

```text
0 1
```

**Compare the result of `%` with 0** whenever you can.

### 3.3 Powers

⚠️ **`^` isn't "to the power of" in C++.** It's bitwise XOR: `2 ^ 3` is **1**. Use `std::pow` from `<cmath>`:

```cpp
#include <cmath>
#include <iostream>

int main()
{
    std::cout << std::pow(3.0, 4.0) << '\n';
    std::cout << (2 ^ 3) << '\n';              // XOR. Not what you wanted
    return 0;
}
```

```text
81
1
```

`std::pow` works with `double`, so big results can have rounding errors. For small integer powers, multiply: `x * x`. Integer powers overflow very quickly: `10` to the 10th is already too big for an `int`.

---

## 4. Increment, Decrement and Side Effects (lesson 6.4)

### 4.1 Prefix and postfix

| | Name | What it does | What the expression gives |
|---|---|---|---|
| `++x` | prefix | adds 1 | the **new** value (`x` itself) |
| `x++` | postfix | copies `x`, adds 1 | the **old** value (the copy) |

`--x` and `x--` work the same way.

```cpp
#include <iostream>

int main()
{
    int x { 5 };
    int y { ++x };                         // x becomes 6, y gets 6
    std::cout << x << ' ' << y << '\n';

    int a { 5 };
    int b { a++ };                         // a becomes 6, b gets the old 5
    std::cout << a << ' ' << b << '\n';
    return 0;
}
```

```text
6 6
6 5
```

**Prefer prefix.** Postfix makes a copy you usually don't need, and prefix is less surprising. On a line by itself, `++x;` and `x++;` have the same effect.

### 4.2 Side effects

A **side effect** is anything that lasts beyond the value: changing a variable, printing, reading input. `=`, `+=`, `++` and `--` have them. `+` and `<` don't.

### 4.3 The danger

⚠️ **If you change a variable in a statement, don't use it anywhere else in that statement.**

```cpp
// undefined behavior: which x is which? (g++ warns: operation on 'x' may be undefined)
int add(int x, int y) { return x + y; }

int main()
{
    int x { 5 };
    int value { add(x, ++x) };    // add(5, 6)? add(6, 6)? not defined
    return value;
}
```

`x = x++`, `x + ++x` and `f(++x, x)` belong to the same family. Ordinary `x = x + y` is fine, because the right side is fully worked out before the assignment.

**It isn't about being clever enough to know the answer.** There is no right answer. Split it into two statements.

---

## 5. The Comma Operator (lesson 6.5)

`(a, b)` evaluates `a`, throws the result away, evaluates `b`, and gives `b`. It has the **lowest precedence of all**, so:

```cpp
int a { 1 };
int b { 2 };
int z {};
z = (a, b);      // z is 2
z = a, b;        // z is 1: means (z = a), b
```

**Avoid it, except in `for` loops** (lesson 8.10), where `++i, --j` is common.

Commas in `f(x, y)` and `int a, b;` are **separators**, not operators.

---

## 6. The Conditional Operator (lesson 6.6)

### 6.1 The form

```
condition ? valueIfTrue : valueIfFalse
```

C++'s only ternary operator. It's a compact `if`/`else` that **produces a value**:

```cpp
#include <iostream>

int main()
{
    int x { 5 };
    int y { 7 };
    int max { (x > y) ? x : y };
    std::cout << "The max is " << max << '\n';

    std::cout << "x is " << ((x < 0) ? "negative" : "not negative") << '\n';
    return 0;
}
```

```text
The max is 7
x is not negative
```

### 6.2 Where it beats `if`

An `if` is a statement, so it can't sit in the middle of an expression or initialize a constant:

```cpp
constexpr bool bigClassroom { false };
constexpr int classSize { bigClassroom ? 30 : 20 };    // an if/else can't do this
```

### 6.3 Parenthesize it

⚠️ **Its precedence is very low.** This compiles and does the wrong thing:

```cpp
#include <iostream>

int main()
{
    int x { 2 };
    int y { 1 };
    int z { 10 - x > y ? x : y };          // means ((10 - x) > y) ? x : y
    std::cout << z << '\n';

    int w { 10 - ((x > y) ? x : y) };      // what was meant
    std::cout << w << '\n';
    return 0;
}
```

```text
2
8
```

And `std::cout << (x < 0) ? "neg" : "pos";` prints `0` or `1`, because `<<` takes the condition first.

**Parenthesize the whole thing inside a bigger expression**, and the condition too if it has operators in it.

### 6.4 Both sides need a common type

`condition ? 1 : 2.5` is fine: both become `double`. `condition ? 5 : "none"` doesn't compile. Mixing signed and unsigned converts to unsigned, with the usual surprises.

**Good for** choosing between two values: an initializer, a return, an argument, something to print. **For anything longer, use `if`.** Never nest them.

---

## 7. Comparisons, and Floating Point (lesson 6.7)

### 7.1 The operators

`>`, `<`, `>=`, `<=`, `==`, `!=`. Each gives a `bool`.

**Don't compare a `bool` with `true` or `false`:**

| Instead of | Write |
|---|---|
| `if (ready == true)` | `if (ready)` |
| `if (ready == false)` | `if (!ready)` |

### 7.2 Floating point

```cpp
#include <iostream>

int main()
{
    double d1 { 100.0 - 99.99 };       // both should be 0.01
    double d2 { 10.0 - 9.99 };

    std::cout << std::boolalpha;
    std::cout << (d1 == d2) << '\n';
    std::cout << (d1 > d2) << '\n';
    return 0;
}
```

```text
false
true
```

Small rounding errors make them differ. So:

- **`==` and `!=`: avoid** if either value was calculated.
- **`<` and `>`: usually fine**, unless the two are nearly equal and a wrong answer there would matter.
- **Comparing with a literal you stored yourself is fine**: `if (gravity == 9.8)` after `constexpr double gravity { 9.8 };`, with the same type on both sides.

### 7.3 Close enough

Check whether the difference is tiny instead:

```cpp
#include <algorithm>    // std::max
#include <cmath>        // std::abs
#include <iostream>

// true if a and b differ by at most absEpsilon,
// or by at most relEpsilon as a fraction of the larger one
bool approximatelyEqual(double a, double b, double absEpsilon, double relEpsilon)
{
    if (std::abs(a - b) <= absEpsilon)          // handles values near zero
        return true;
    return std::abs(a - b) <= (std::max(std::abs(a), std::abs(b)) * relEpsilon);
}

int main()
{
    double d1 { 100.0 - 99.99 };
    double d2 { 10.0 - 9.99 };
    std::cout << std::boolalpha << approximatelyEqual(d1, d2, 1e-12, 1e-8) << '\n';
    return 0;
}
```

```text
true
```

**Why two tolerances?**

- **Absolute only** (`|a − b| < 0.00001`): fine near 1, too strict for millions, too loose for tiny numbers.
- **Relative only**: scales with the numbers, but fails near zero, where a fraction of almost nothing is almost nothing.
- **Both**: absolute for near zero, relative for everything else. `1e-12` and `1e-8` are reasonable starting values.

*(This part of the lesson is optional. Know the idea and where to find the function.)*

---

## 8. Logical Operators (lesson 6.8)

### 8.1 The three

| Operator | Name | True when |
|---|---|---|
| `!x` | NOT | `x` is false |
| `x \|\| y` | OR | either is true, or both |
| `x && y` | AND | both are true |

### 8.2 NOT binds tightly

⚠️ `!x > y` means `(!x) > y`. **Parenthesize what you're negating:** `!(x > y)`.

### 8.3 Say each comparison in full

⚠️ `if (value == 0 || 1)` **is always true**: `1` on its own converts to `true`. Write `if (value == 0 || value == 1)`.

⚠️ `if (10 < x < 20)` **is also always true**: `10 < x` gives 0 or 1, and both are under 20. Write `if (10 < x && x < 20)`.

### 8.4 Short-circuit evaluation

**If the left side settles the answer, the right side is never evaluated:**

- `false && ...` is already false
- `true || ...` is already true

```cpp
#include <iostream>

int main()
{
    int divisor { 0 };
    int total { 10 };

    if (divisor != 0 && total / divisor > 2)       // safe: division never happens
        std::cout << "big\n";
    else
        std::cout << "skipped\n";

    int x { 2 };
    int y { 1 };
    if (x == 1 && ++y == 2)
        std::cout << "matched\n";
    std::cout << y << '\n';                        // ++y never ran
    return 0;
}
```

```text
skipped
1
```

**The first is a very useful pattern: put the safety check on the left.** The second is a trap: don't put side effects on the right.

`&&` and `||` are the exception to §1.4: their left operand is always evaluated first.

### 8.5 Mixing AND and OR

**`&&` has higher precedence than `||`.** `a || b && c` means `a || (b && c)`. Nobody should have to remember that. **Always parenthesize when you mix them.**

### 8.6 De Morgan's laws

Taking a NOT inside parentheses **flips the operator too**:

| | is the same as |
|---|---|
| `!(x && y)` | `!x \|\| !y` |
| `!(x \|\| y)` | `!x && !y` |

"Not (cold and wet)" means "not cold **or** not wet". With comparisons, each one flips: `!(x >= 1 && x <= 10)` is `x < 1 || x > 10`, which is the usual out-of-range check.

### 8.7 XOR, and the spelled-out versions

There's no logical XOR operator. For two `bool`s, **`a != b`** does it: true when exactly one of them is true.

C++ also accepts the words `and`, `or` and `not`. Prefer the symbols, since that's what other people's code uses.

⚠️ **`&` and `|` aren't `&&` and `||`.** The single versions work on bits, and they don't short-circuit.

---

## 9. Common Mistakes

| Mistake | What it really does | Fix |
|---|---|---|
| `x ^ 2` for x squared | bitwise XOR | `x * x` |
| `if (x == 1 \|\| 2)` | always true | `x == 1 \|\| x == 2` |
| `if (0 < x < 10)` | always true | `0 < x && x < 10` |
| `!x == y` | `(!x) == y` | `!(x == y)`, or `x != y` |
| `x % 2 == 1` for odd | fails on negative numbers | `x % 2 != 0` |
| `f(x, ++x)` | undefined or unspecified | two statements |
| `x = x++` | don't | `++x` |
| `cout << a > b` | `(cout << a) > b`, an error | `cout << (a > b)` |
| `cout << c ? "a" : "b"` | prints `c` | parenthesize it all |
| `d1 == d2` on calculated doubles | often false | an approximate comparison |
| `a \|\| b && c` | `a \|\| (b && c)` | parentheses |
| `1 / 3 * x` | 0 | `x / 3.0` |
| `n != 0` on the right of `&&` | the division already happened | put the check on the left |

---

## 10. Key Takeaways

- **Precedence and associativity group** the expression. They don't decide the order operands are evaluated in, which is mostly unspecified.
- Parenthesize anything mixed.
- Integer division drops the fraction. Dividing an integer by zero is undefined.
- `%` takes the sign of the left operand, so compare it with 0.
- No power operator: `std::pow`, or multiply.
- `++x` gives the new value, `x++` the old. Prefer `++x`.
- Change a variable at most once per statement, and don't use it elsewhere in that statement.
- `?:` is an expression, so it can initialize a `constexpr`. Parenthesize it.
- Compare calculated `double`s with a tolerance.
- `&&` and `||` **short-circuit**: safety check first, no side effects second.
- `&&` before `||`, and `!` before nearly everything.
- De Morgan: moving a `!` inside flips `&&` and `||`.

---

## 11. Glossary

| Term | Definition |
|---|---|
| **Associativity** | Which way operators of equal precedence group |
| **Compound expression** | One with two or more operators |
| **Conditional operator** | `?:` |
| **De Morgan's laws** | How NOT distributes over AND and OR |
| **Epsilon** | The tolerance in an approximate comparison |
| **Integer division** | Division of integers that drops the fraction |
| **Modifying operator** | One that changes an operand |
| **Order of evaluation** | The order operands are worked out. Mostly unspecified |
| **Postfix / prefix** | Operator after / before its operand |
| **Precedence** | Which operators group first |
| **Relational operator** | One that compares two values |
| **Remainder operator** | `%`, also called modulo |
| **Short-circuit evaluation** | Skipping the right operand when the left decides the result |
| **Side effect** | A lasting effect beyond the returned value |
| **Unspecified** | Left to the compiler, with no need to document it |
| **XOR** | True when exactly one of two conditions is true |

---

## 12. Questions to Test Your Understanding

1. Add parentheses to show how each is grouped: (a) `x = 3 + 4 + 5` (b) `x = y = z` (c) `z *= ++y + 5` (d) `a || b && c || d`

   <details>
   <summary>Answer</summary>

   - (a) `x = ((3 + 4) + 5)`
   - (b) `x = (y = z)`
   - (c) `z *= ((++y) + 5)`
   - (d) `(a || (b && c)) || d`

   </details>

2. What's `6 + 5 * 4 % 3`?

   <details>
   <summary>Answer</summary>

   **8.** `*` and `%` are at the same level and go left to right: `5 * 4` is 20, `20 % 3` is 2, `6 + 2` is 8.

   </details>

3. What does this print?

   ```cpp
   #include <iostream>

   int main()
   {
       int x { 3 };
       int y { x++ };
       int z { ++x };
       std::cout << x << y << z << '\n';
       return 0;
   }
   ```

   <details>
   <summary>Answer</summary>

   **`535`**. `x++` gives the old 3 and makes `x` 4. `++x` makes it 5 and gives 5.

   </details>

4. Evaluate each: (a) `(5 > 6 || 4 > 3) && (7 > 8)` (b) `!(7 > 6 || 3 > 4)` (c) `true || false && false`

   <details>
   <summary>Answer</summary>

   (a) `(false || true) && false` is **false** (b) `!(true)` is **false** (c) `true || (false && false)` is **true**

   </details>

5. Why might `print(getValue(), getValue());` show the user's two numbers in the wrong order? How do you fix it?

   <details>
   <summary>Answer</summary>

   Function arguments can be evaluated in **any order**, so the second call may run first. Read into two variables in separate statements, then pass those.

   </details>

6. Rewrite using De Morgan's laws, with no `!` outside parentheses: `!(age < 13 || age > 19)`

   <details>
   <summary>Answer</summary>

   `age >= 13 && age <= 19`. The `||` becomes `&&`, and each comparison is reversed.

   </details>

7. Is this safe when `count` is 0? What if the two conditions are swapped?

   ```cpp
   if (count > 0 && total / count > 50)
       std::cout << "pass\n";
   ```

   <details>
   <summary>Answer</summary>

   Safe. `count > 0` is false, so `&&` **short-circuits** and the division never happens. Swapped, the division by zero comes first: undefined behavior.

   </details>

8. Correct this: `std::cout << "You are " << age >= 18 ? "an adult" : "a minor";`

   <details>
   <summary>Answer</summary>

   `std::cout << "You are " << ((age >= 18) ? "an adult" : "a minor");`

   Without the parentheses, `<<` is applied first, and the compiler then tries to compare `std::cout` with 18.

   </details>

9. `isEven` can be written `return (x % 2) == 0;`. Write it with `!`, and explain why it works.

   <details>
   <summary>Answer</summary>

   `return !(x % 2);`. The remainder converts to `bool`: 0 is `false` and anything else, including -1, is `true`. `!` flips it. The parentheses matter: `!x % 2` would be `(!x) % 2`.

   </details>

10. A loop adds `0.1` ten times and checks `if (total == 1.0)`. The check fails. Give two fixes.

    <details>
    <summary>Answer</summary>

    Either compare with a tolerance, such as `approximatelyEqual(total, 1.0, 1e-12, 1e-8)`, or **avoid the problem**: count in integers (tenths) and convert at the end. The second is better when it's possible, which is why money is kept in cents.

    </details>

11. Given `int x { 4 };`, what are the values of `x` and `y` after `int y { (x > 3) ? x-- : x++ };`?

    <details>
    <summary>Answer</summary>

    `x > 3` is true, so only `x--` is evaluated. It gives the **old** value, so **`y` is 4 and `x` is 3**. The other branch never runs.

    </details>

---

## 13. Practice Ideas for Your Own Files

1. The chapter quiz: `getQuantityPhrase(int)` returns `"no"`, `"a single"`, `"a couple of"`, `"a few"` or `"many"`, and `getApplesPluralized(int)` returns `"apple"` or `"apples"` using `?:`. Decide on the return type with [Chapter 5 §9.6](../Chapter%205/Chapter%205%20-%20Constants%20and%20Strings%20-%20Study%20Guide.md).
2. Even or odd, with the test in a `constexpr bool isEven(int)`. Try `-3`.
3. Read a number of seconds and print hours, minutes and seconds using `/` and `%`.
4. Write a leap-year test as one expression: divisible by 4, and not by 100 unless also by 400. Parenthesize it.
5. Add input range checking to the Week 1 converter's menu: `choice < 1 || choice > 4`.

---

## 14. Where This Goes Next

- **[Chapter 4](../Chapter%204/Chapter%204%20-%20Fundamental%20Data%20Types%20-%20Study%20Guide.md)**: integer division and rounding errors, which §2 and §7 depend on.
- **Chapter O**, bitwise operators, is optional, and the plan skips it for now.
- **[Chapter 8](../Chapter%208/Chapter%208%20-%20Control%20Flow%20-%20Study%20Guide.md)**: conditions put to work in loops, and the one good home for the comma operator.
- **[Chapter 10](../Chapter%2010/Chapter%2010%20-%20Type%20Conversion,%20Aliases,%20and%20Deduction%20-%20Study%20Guide.md)**: what happens when an operator's operands have different types.
- **Chapter 21** (Week 4): giving these operators a meaning for your own types.
- **[Week 1 build](../Weekly%20Practice%20Builds/week1_unit_converter/main.cpp)**: everything up to here. It's scheduled for Saturday, January 2.

**Week 1 checkpoint from the plan:** *can you write a multi-file program and find a bug with the debugger?* If not, go back to [Chapter 2](../Chapter%202/Chapter%202%20-%20Functions%20and%20Files%20-%20Study%20Guide.md) and [Chapter 3](../Chapter%203/Chapter%203%20-%20Debugging%20C++%20Programs%20-%20Study%20Guide.md) before Week 2.

---

*End of Chapter 6. Precedence groups an expression, and doesn't tell you what runs first. Use parentheses for the grouping and separate statements for the order. Keep side effects apart, compare doubles with a tolerance, write out every comparison, and use the short circuit in `&&` to guard the risky half of a condition.*
