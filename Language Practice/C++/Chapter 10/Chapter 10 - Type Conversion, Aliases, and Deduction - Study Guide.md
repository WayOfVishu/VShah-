# LearnCpp: Modern C++
## Chapter 10 — Type Conversion, Type Aliases, and Type Deduction
**Source:** [learncpp.com, Chapter 10](https://www.learncpp.com/#Chapter10), lessons 10.1 to 10.9 and the chapter quiz
**In the plan:** Wednesday, January 6, Week 2, together with [Chapter 9](../Chapter%209/Chapter%209%20-%20Error%20Detection%20and%20Handling%20-%20Study%20Guide.md) ([Learning Plan](../Learning%20Plan.md))

---

**Three topics, all about types:** what happens when a value of one type is used where another is wanted, how to give a type a second name, and how to let the compiler work the type out.

| § | Topic | Lessons |
|---|---|---|
| **§1–§5** | **Implicit conversion**: promotions, numeric conversions, narrowing, arithmetic | 10.1–10.5 |
| **§6** | **Explicit conversion**: casts | 10.6 |
| **§7** | **Type aliases**: `using` | 10.7 |
| **§8–§9** | **Type deduction**: `auto` | 10.8–10.9 |

**You already know most of the conclusions** from [Chapter 4](../Chapter%204/Chapter%204%20-%20Fundamental%20Data%20Types%20-%20Study%20Guide.md). This chapter supplies the rules. They matter now because **[Chapter 11](../Chapter%2011/Chapter%2011%20-%20Function%20Overloading%20and%20Function%20Templates%20-%20Study%20Guide.md) uses them**: which overload is called depends on whether a conversion is a *promotion* (§2) or a *numeric conversion* (§3).

**The practical rules:**

1. Initialize with braces, so narrowing gets reported (§4.2).
2. When you do want to narrow, write `static_cast`.
3. Don't mix signed and unsigned.
4. Use `auto` when the type is obvious or doesn't matter. Write it out when it does.

**About this guide.** Written in its own words with its own examples. Programs were compiled with g++ 13.2 (`-std=c++20 -Wall -Wextra`), and the outputs shown are real. Points beyond the lessons are marked *(context)*.

---

## 1. Implicit Type Conversion (lesson 10.1)

**Why it's needed:** `3` as an `int` and `3.0` as a `float` are completely different bit patterns. Copying the bits across wouldn't work, so the value has to be **converted**, which makes a new value of the target type.

**Implicit conversion** (or *coercion*) is done by the compiler whenever one type is supplied and another expected:

```cpp
double half(int x)
{
    return x / 2.0;               // x becomes a double for the division
}

void examples()
{
    double d { 3 };               // initializing: int to double
    d = 6;                        // assigning
    if (5) { }                    // condition: int to bool
    half('a');                    // argument: char to int
    static_cast<void>(d);
}
```

The built-in rules are the **standard conversions**. If there's no route from one type to the other, or you used braces and data could be lost, it's a compile error:

```cpp
// does not compile: no conversion from text to int
int x { "14" };
```

---

## 2. Promotions (lesson 10.2)

**A numeric promotion** converts a small type to a bigger one the CPU handles more naturally. It always **preserves the value**, so it's silent.

| Kind | From | To |
|---|---|---|
| **Floating point promotion** | `float` | `double` |
| **Integral promotion** | `bool`, `char`, `signed char`, `unsigned char`, `short`, `unsigned short` | `int` (or `unsigned int`, if `int` can't hold every value) |

`bool` becomes 0 or 1.

**What it's for:** one function can serve several types.

```cpp
#include <iostream>

void printInt(int x)
{
    std::cout << x << '\n';
}

int main()
{
    printInt(2);
    short s { 3 };
    printInt(s);          // promoted
    printInt('a');        // promoted: 97
    printInt(true);       // promoted: 1
    return 0;
}
```

```text
2
3
97
1
```

⚠️ **Not every widening is a promotion.** `short` to `long`, `int` to `long long`, and `int` to `double` are **numeric conversions** (§3), even though they're safe. Promotion only goes to `int` or `double`. The difference decides overloads in Chapter 11.

---

## 3. Numeric Conversions (lesson 10.3)

**Every other conversion between the fundamental types.** Three levels of safety:

| Category | What can happen | Example |
|---|---|---|
| **Value-preserving** | nothing: always safe | `int` → `long long`, `short` → `double` |
| **Reinterpretive** | the value may change, but no data is lost: converting back restores it | `int` → `unsigned int` |
| **Lossy** | data can be lost | `double` → `int`, `double` → `float`, `int` → `char` |

```cpp
#include <iomanip>
#include <iostream>

int main()
{
    int a = 3.5;                          // lossy: the fraction is dropped
    float f = 0.123456789;                // lossy: float is good for about 7 digits
    unsigned int u = static_cast<unsigned int>(-5);      // reinterpretive
    int back = static_cast<int>(u);                      // and back

    std::cout << a << '\n';
    std::cout << std::setprecision(9) << f << '\n';
    std::cout << u << ' ' << back << '\n';
    return 0;
}
```

```text
3
0.123456791
4294967291 -5
```

(Copy-initialization with `=` is used here because braces would refuse the first line.)

**A value that doesn't fit the target's range** gives a surprising result. For unsigned targets it wraps, and for signed ones it wraps since C++20.

⚠️ **Compilers often don't warn about signed/unsigned conversions** by default. Add `-Wsign-conversion` to see them.

---

## 4. Narrowing Conversions (lesson 10.4)

### 4.1 What counts

**A narrowing conversion might not be able to hold every value of the source type:**

- floating point → integer
- a wider floating point type → a narrower one, unless it's `constexpr` and in range
- integer → floating point, unless it's `constexpr` and stored exactly
- integer → an integer type that can't hold all its values, unless it's `constexpr` and fits

### 4.2 Braces forbid it

```cpp
// does not compile: narrowing a constant double to int
int n { 5.5 };
```

⚠️ **g++ is softer than the rules here.** The language makes every narrowing conversion in braces an error. g++ gives an **error** only when the value is a constant, as above. For an ordinary variable it gives a **warning** and compiles anyway:

```cpp
// warns: narrowing conversion of 'd' from 'double' to 'int'
double d { 5.5 };
int n { d };                    // n is 5
```

Add `-Werror=narrowing` (or `-pedantic-errors`) to get an error every time. Visual Studio and Clang already do that.

**`static_cast` says you mean it:** `int n { static_cast<int>(d) };`. That's the best practice for any intentional narrowing.

### 4.3 The `constexpr` exception

If the source is a constant expression, the compiler knows the value and can check it:

```cpp
constexpr int n1 { 5 };
unsigned int u1 { n1 };         // fine: 5 fits

unsigned int u2 { 5 };          // fine: 5 is a literal
```

```cpp
// does not compile: -5 doesn't fit in an unsigned int
constexpr int n2 { -5 };
unsigned int u { n2 };
```

```cpp
// warns: n isn't constexpr, so the compiler can't rely on its value
int n { 5 };
unsigned int u { n };
```

That's why `float f { 1.5 };` and `long long x { 5 };` work with no suffix.

⚠️ **Two odd cases:** floating point to integer is **always** narrowing, even for `5.0`. And `constexpr double` to `float` is **never** narrowing within range, even if digits are lost.

---

## 5. Arithmetic Conversions (lesson 10.5)

### 5.1 The rules

`+ - * / %`, the comparisons, and the two sides of `?:` need **both operands to have the same type**. If they don't, the **usual arithmetic conversions** apply. Simplified:

1. If either is floating point, the integer is converted to it. If both are, the smaller is converted to the bigger.
2. Otherwise both are **promoted** (§2). Then, if they still differ, the lower-ranked is converted to the higher.

**Rank:** `long double` > `double` > `float` > `long long` > `long` > `int`.

| Expression | Result type | Why |
|---|---|---|
| `2 + 3.5` | `double` | `int` → `double` |
| `short + short` | **`int`** | both promoted |
| `'a' + 1` | `int` | `char` promoted |
| `5u - 10` | **`unsigned int`** | same rank, and unsigned wins |

### 5.2 The signed/unsigned trap

```cpp
#include <iostream>

int main()
{
    std::cout << 5u - 10 << '\n';                       // -5 as unsigned
    std::cout << std::boolalpha << (-3 < 5u) << '\n';   // -3 becomes huge
    return 0;
}
```

```text
4294967291
false
```

**When an `int` meets an `unsigned int`, the `int` is converted.** Same lesson as Chapter 4 §5: keep to signed.

*(`std::common_type_t<int, double>` from `<type_traits>` gives you the type these rules would choose. It appears again in Chapter 11.)*

---

## 6. Casts (lesson 10.6)

### 6.1 `static_cast`

```cpp
#include <iostream>

int main()
{
    int x { 10 };
    int y { 4 };
    std::cout << x / y << '\n';                          // integer division
    std::cout << static_cast<double>(x) / y << '\n';     // x becomes 10.0, then y follows
    std::cout << static_cast<double>(x / y) << '\n';     // too late: already 2
    return 0;
}
```

```text
2
2.5
2
```

`static_cast<T>(value)` makes a **temporary** of type `T`. The original isn't changed. It's checked at compile-time: a conversion that makes no sense is refused.

### 6.2 The other casts

| Cast | Use |
|---|---|
| **`static_cast`** | **nearly always this one** |
| `dynamic_cast` | inheritance (Chapter 25) |
| `const_cast` | adds or removes `const`. Avoid |
| `reinterpret_cast` | reinterprets the bits. Avoid |
| C-style: `(double)x` or `double(x)` | **avoid** |

**Why not the C-style cast?** It tries several kinds of cast in turn, so it can quietly do a `const_cast` or `reinterpret_cast` you didn't intend. It's also hard to search for.

### 6.3 `static_cast<int>(x)` or `int { x }`?

The braces version refuses narrowing, and it's harder to spot. For a conversion, **prefer `static_cast`**.

**Compound assignment hides a narrowing conversion:** `int i { 100 }; i = i / 2.5;` gives 40, with a warning on strict settings. Write `i = static_cast<int>(i / 2.5);`.

---

## 7. Type Aliases (lesson 10.7)

### 7.1 `using`

```cpp
using Distance = double;            // Distance is another name for double

Distance toWork { 3.4 };            // exactly the same as double toWork { 3.4 };
```

- **Naming:** start with a capital, no suffix.
- They follow scope rules like any other name. Put shared ones in a header.

⚠️ **An alias isn't a new type.** The compiler sees only `double`, so it won't catch this:

```cpp
using Miles = double;
using Celsius = double;

Miles far { 5.0 };
Celsius warm { far };               // nonsense, and it compiles
```

For real protection you need a class or an enum.

### 7.2 `typedef`

The older way: `typedef double Distance;`. It means the same and is harder to read, since the new name comes last and gets lost in complicated types. **Prefer `using`.** You'll see `typedef` in older code.

### 7.3 When to use one

| Use | Example |
|---|---|
| **Shorten a long type** | `using Scores = std::vector<std::pair<std::string, int>>;` |
| **Platform differences** | `std::int32_t` is an alias |
| **Say what a value means** | `using TestScore = int;` |
| **Change a type in one place** | `using StudentId = int;`, later `long long` |

**Use them sparingly.** Each one is another name the reader has to look up. For something simple, a good variable name does the job.

---

## 8. `auto` for Variables (lesson 10.8)

### 8.1 Basics

**`auto` tells the compiler to use the initializer's type:**

```cpp
#include <iostream>

int add(int x, int y) { return x + y; }

int main()
{
    auto d { 5.0 };              // double
    auto i { 1 + 2 };            // int
    auto sum { add(5, 6) };      // int
    auto f { 1.5f };             // float: the suffix matters here
    std::cout << d << ' ' << i << ' ' << sum << ' ' << f << '\n';
    return 0;
}
```

```text
5 3 11 1.5
```

This isn't a "changing type" as in Python. `d` is a `double` for good.

**There has to be something to deduce from:**

```cpp
// does not compile: nothing to work out the type from
auto x;
```

### 8.2 Two surprises

**It drops `const`.** Put it back if you want it:

```cpp
const int a { 5 };
auto b { a };              // int, not const int
const auto c { a };        // const int
constexpr auto e { 7 };    // const int, usable at compile-time
```

**String literals become `const char*`**, not `std::string`. For a real string type, use a suffix, or write the type:

```cpp
using namespace std::literals;
auto s1 { "text" };        // const char*
auto s2 { "text"s };       // std::string
auto s3 { "text"sv };      // std::string_view
```

*(References are dropped as well. That's in lesson 12.14.)*

### 8.3 When to use it

| For | Against |
|---|---|
| No conversions by accident | The reader can't see the type |
| Can't be left uninitialized | A wrong initializer gives a wrong type: `auto y { 5 };` where you wanted a `double` |
| Shortens long type names | If a function's return type changes, yours changes too |

**The best practice:** use `auto` when the exact type doesn't matter. Write the type when it does, or when seeing it helps. **While you're learning, writing the types out is good practice.**

---

## 9. `auto` for Functions (lesson 10.9)

### 9.1 Return type deduction

```cpp
auto add(int x, int y)        // the compiler works out: int
{
    return x + y;
}
```

- Every `return` must give the **same type**.
- ⚠️ **It can't be used before it's defined.** A forward declaration isn't enough, so it doesn't work across files.

**Prefer to write the return type.** It's documentation, and it works in headers.

### 9.2 Trailing return type

Another place to put the type, with no deduction involved:

```cpp
auto add(int x, int y) -> int
{
    return x + y;
}
```

Useful when the type is long, or depends on the parameters. You'll also see it in lambdas (Chapter 20).

### 9.3 `auto` parameters

`void print(auto x)` works from C++20, and it's **not** type deduction. It makes a **function template** ([Chapter 11 §8.4](../Chapter%2011/Chapter%2011%20-%20Function%20Overloading%20and%20Function%20Templates%20-%20Study%20Guide.md)).

---

## 10. Common Mistakes

| Mistake | Result | Fix |
|---|---|---|
| `static_cast<double>(a / b)` | integer division has already happened | cast an operand |
| `int x = someDouble;` | silent loss | braces, or `static_cast` |
| `size - 1 < i` with unsigned `size` of 0 | wraps to a huge number | signed |
| Expecting `short + short` to be `short` | it's `int` | cast back if needed |
| `(int)x` | could do more than you think | `static_cast<int>(x)` |
| Thinking an alias gives type safety | it's only a name | class or enum |
| `auto s { "hi" };`, then `s.length()` | it's a `const char*` | `"hi"s`, or `std::string s` |
| `auto x { constVar };`, expecting `const` | not const | `const auto` |
| `auto` function declared in a header, defined in a `.cpp` | can't be used before its definition | write the type |
| `int { 3.7 }` to truncate | error: narrowing | `static_cast<int>(3.7)` |

---

## 11. Key Takeaways

- A conversion makes a **new value**. The original stays as it was.
- **Promotion:** small types to `int`, `float` to `double`. Always safe.
- **Numeric conversion:** everything else. Safe, reinterpretive or lossy.
- **Narrowing** in braces isn't allowed, unless a `constexpr` value is known to fit. g++ makes it an error for constants and a warning for variables.
- Mixed arithmetic converts to the higher-ranked type. `int` with `unsigned int` gives **unsigned**.
- Anything smaller than `int` becomes `int` in arithmetic.
- `static_cast` for intentional conversions. No C-style casts.
- `using Name = Type;` makes another name, not another type.
- `auto` takes the initializer's type, and drops `const` and references.
- Write return types out.

---

## 12. Glossary

| Term | Definition |
|---|---|
| **Arithmetic conversions** | The rules that give two operands a common type |
| **`auto`** | Asks the compiler to deduce a type |
| **C-style cast** | `(type)value`. Avoid |
| **Cast** | An explicit request for a conversion |
| **Coercion** | Another word for implicit conversion |
| **Explicit conversion** | One the programmer writes |
| **Implicit conversion** | One the compiler does by itself |
| **Lossy conversion** | One where data can be lost |
| **Narrowing conversion** | One where the target may not hold every source value |
| **Numeric conversion** | A conversion between fundamental types that isn't a promotion |
| **Numeric promotion** | A value-preserving conversion of a small type to `int` or `double` |
| **Rank** | The order that decides which type wins in mixed arithmetic |
| **Reinterpretive conversion** | Signed to unsigned or back: may change the value, loses no data |
| **Trailing return type** | `auto f() -> int` |
| **Type alias** | Another name for a type, made with `using` |
| **Type deduction** | The compiler working out a type from an initializer |
| **`typedef`** | The old way to make a type alias |
| **Value-preserving** | Every source value survives |

---

## 13. Questions to Test Your Understanding

1. Promotion, numeric conversion (safe or narrowing), or neither? (a) `char` → `int` (b) `int` → `long long` (c) `float` → `double` (d) `double` → `float` (e) `short` → `double` (f) `int` → `int`

   <details>
   <summary>Answer</summary>

   - (a) promotion
   - (b) numeric conversion, safe. Not a promotion, though it widens
   - (c) promotion
   - (d) numeric conversion, narrowing
   - (e) numeric conversion, safe
   - (f) neither: no conversion needed

   </details>

2. What type is each? (a) `5 + 2.0f` (b) `'a' + 'b'` (c) `5.0 + 2.0f` (d) `3u + 4` (e) `true + true`

   <details>
   <summary>Answer</summary>

   (a) `float` (b) `int`: both promoted (c) `double` (d) `unsigned int` (e) `int`, with value 2

   </details>

3. By the language rules, which of these are allowed?

   ```
   int a { 3.0 };            // A
   double b { 3 };           // B
   char c { 65 };            // C
   int n { 65 }; char d { n };   // D
   unsigned int e { -1 };    // E
   float f { 0.1 };          // F
   ```

   <details>
   <summary>Answer</summary>

   **B, C and F.**

   - A: floating point to integer is always narrowing.
   - B: `int` to `double`, and 3 is stored exactly.
   - C: 65 is a constant that fits.
   - D: `n` isn't `constexpr`, so the compiler can't rely on it fitting. (g++ only warns about this one. A and E are errors everywhere.)
   - E: −1 doesn't fit.
   - F: a constant in `float`'s range. The lost digits don't count.

   </details>

4. `int correct { 17 }; int total { 20 };`. Write an expression for the percentage as a `double`, and give two *wrong* versions that compile.

   <details>
   <summary>Answer</summary>

   Right: `static_cast<double>(correct) / total * 100`, which is 85.

   Wrong: `correct / total * 100` is 0. `static_cast<double>(correct / total) * 100` is also 0, because the integer division happens before the cast.

   </details>

5. What type does `auto` give? (a) `auto a { 5 };` (b) `auto b { "hi" };` (c) `const double x { 1.0 }; auto c { x };` (d) `auto d { 'a' + 0 };`

   <details>
   <summary>Answer</summary>

   (a) `int` (b) `const char*` (c) `double`: `const` is dropped (d) `int`

   </details>

6. Will this compile? Is it a good idea?

   ```cpp
   using Degrees = double;
   using Radians = double;

   double sine(Radians angle);

   void test()
   {
       Degrees d { 90.0 };
       sine(d);
   }
   ```

   <details>
   <summary>Answer</summary>

   It compiles. Both aliases are just `double`, so nothing stops you passing degrees where radians are wanted. The aliases document the intention but don't enforce it. Enforcing it takes a separate type for each.

   </details>

7. Why might `for (auto i { length }; i >= 0; --i)` never end, if `length` came from `name.length()`?

   <details>
   <summary>Answer</summary>

   `length()` returns an **unsigned** type, and `auto` keeps it. An unsigned value is always `>= 0`, and after 0 it wraps. `auto` hid the problem. Write `int i { static_cast<int>(name.length()) }`.

   </details>

8. `auto divide(int a, int b) { if (b == 0) return 0; return static_cast<double>(a) / b; }` doesn't compile. Why, and what's the fix?

   <details>
   <summary>Answer</summary>

   The two `return`s give different types, `int` and `double`, so the compiler can't deduce one. Return `0.0`, or better, declare the return type as `double`.

   </details>

9. Why is `static_cast<int>(x)` better than `(int)x`, when they usually do the same?

   <details>
   <summary>Answer</summary>

   The C-style cast can silently become a `const_cast` or `reinterpret_cast` if the types call for it, and it hides mistakes. `static_cast` does one thing, refuses conversions that don't make sense, shows your intent, and is easy to search for.

   </details>

---

## 14. Practice Ideas for Your Own Files

1. Print `typeid(expression).name()` (from `<typeinfo>`) for question 2's expressions. g++ prints codes: `i` int, `j` unsigned, `d` double, `f` float.
2. Compile an earlier program with `-Wconversion -Wsign-conversion` added, and fix what it reports.
3. Write an averaging function that takes a total and a count as `int` and returns a `double`. Test it with 7 and 2.
4. Rewrite the Week 1 converter's functions with `Celsius` and `Fahrenheit` aliases. Then pass the wrong one on purpose, and see that nothing complains.

---

## 15. Where This Goes Next

- **[Chapter 4](../Chapter%204/Chapter%204%20-%20Fundamental%20Data%20Types%20-%20Study%20Guide.md)**: ranges, wrap-around and precision, behind §3's categories.
- **[Chapter 11](../Chapter%2011/Chapter%2011%20-%20Function%20Overloading%20and%20Function%20Templates%20-%20Study%20Guide.md)**: next in the plan. Promotions beat numeric conversions when choosing an overload, and templates don't convert at all.
- **[Chapter 12](../Chapter%2012/Chapter%2012%20-%20References%20and%20Pointers%20-%20Study%20Guide.md)**: how `auto` treats references and pointers (lesson 12.14).
- **[Chapter 14](../Chapter%2014/Chapter%2014%20-%20Introduction%20to%20Classes%20-%20Study%20Guide.md)**: conversions involving your own types, and `explicit`, which switches them off.

---

*End of Chapter 10. The compiler will quietly convert almost anything to almost anything, usually harmlessly. Know the two places it isn't harmless, narrowing and signed meeting unsigned. Let braces catch the first, avoid the second, and use `static_cast` when you mean it. Aliases rename types and `auto` infers them, and neither changes what the type is.*
