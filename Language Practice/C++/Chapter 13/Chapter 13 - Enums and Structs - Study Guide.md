# LearnCpp: Modern C++
## Chapter 13 — Compound Types: Enums and Structs
**Source:** [learncpp.com, Chapter 13](https://www.learncpp.com/#Chapter13), lessons 13.1 to 13.15, the lesson on language references, and the chapter quiz
**In the plan:** Tuesday, January 12, Week 3 ([Learning Plan](../Learning%20Plan.md))

---

**From here on, you make your own types.** Two kinds in this chapter:

| | Enum | Struct |
|---|---|---|
| **For** | **one choice** from a fixed list | **several values** that belong together |
| **Example** | a color, a direction, a result code | a date, a point, an employee |
| **Replaces** | "magic numbers" like `2` for blue | five separate variables passed around together |

| § | Topic | Lessons |
|---|---|---|
| **§1** | Program-defined types | 13.1 |
| **§2–§5** | **Enums**: unscoped, conversions, printing, scoped | 13.2–13.6 |
| **§6–§9** | **Structs**: making, initializing, passing, nesting | 13.7–13.12 |
| **§10–§11** | **Class templates**, CTAD, alias templates | 13.13–13.15 |
| **§12** | Reading a language reference | end of chapter |

**Which enum should you use?** `enum class`, unless you have a reason not to (§5).

**The most used parts this week:** `enum class` and structs with default values. The [bank account](../Weekly%20Practice%20Builds/week3_bank_account/bank_account.h) returns an `enum class TransactionResult`, and you've already read `GameSettings` in Week 2. §10 and §11 are worth a first read now, and make more sense after Chapter 16.

**About this guide.** Written in its own words with its own examples. Programs were compiled with g++ 13.2 (`-std=c++20 -Wall -Wextra`), and the outputs shown are real. Points beyond the lessons are marked *(context)*.

---

## 1. Program-Defined Types (lesson 13.1)

```cpp
struct Fraction                 // a type definition: describes, makes no object
{
    int numerator {};
    int denominator {};
};                              // the semicolon is required

Fraction half { 1, 2 };         // now make an object of that type
```

- **Name types with a capital and no suffix:** `Fraction`, not `fraction` or `Fraction_t`.
- ⚠️ **Don't forget the `;` after the closing brace.** The error often appears on the *next* line, which looks fine.
- **Used in one file?** Define it there, near its first use. **Used in several?** Put it in a header named after it, `Fraction.h`, with a header guard.
- **Types are partly exempt from the one definition rule:** each file that uses one needs the full definition, so they must be in the header. The definitions must be identical.

*(Strictly, "user-defined" includes the standard library's types, like `std::string`. "Program-defined" means yours.)*

---

## 2. Unscoped Enumerations (lesson 13.2)

```cpp
#include <iostream>

enum Color
{
    red,
    green,
    blue,          // a trailing comma is allowed, and handy
};

int main()
{
    Color shirt { blue };

    if (shirt == blue)
        std::cout << "It's blue\n";

    switch (shirt)
    {
    case red:   std::cout << "R\n"; break;
    case green: std::cout << "G\n"; break;
    case blue:  std::cout << "B\n"; break;
    }
    return 0;
}
```

```text
It's blue
B
```

- `Color` is the **enumeration**. `red`, `green` and `blue` are its **enumerators**, and each is a compile-time constant.
- **Names:** types start with a capital, enumerators with a lowercase letter.
- **Each enum is a distinct type.** You can't put a `Pet` value in a `Color`.

**Uses:** results and error codes (`success`, `fileNotFound`), states, directions, days, and options for a function such as `sortBy(byName)`.

⚠️ **The problem with unscoped enums: the enumerators leak into the surrounding scope.** Two enums that both have `blue` clash:

```cpp
// does not compile: blue is declared twice
enum Color { red, green, blue };
enum Feeling { happy, tired, blue };
```

You can wrap each one in a namespace. `enum class` (§5) solves it better.

---

## 3. Enumerators and Integers (lesson 13.3)

### 3.1 The numbers underneath

**Every enumerator has an integer value**, counting from 0:

```cpp
enum Animal
{
    cat = -3,       // set by hand
    dog,            // -2: previous + 1
    pig,            // -1
    horse = 5,
    giraffe = 5,    // allowed, but now you can't tell it from horse
    chicken,        // 6
};
```

**Leave the values alone** unless you need particular ones.

**Zero is special:** `Animal a {};` gives the value 0, even if no enumerator has it. So **let 0 be the sensible default**, or `unknown`.

### 3.2 Conversions

| Direction | Unscoped enum |
|---|---|
| enum → integer | **automatic.** `std::cout << shirt` prints `2` |
| integer → enum | needs `static_cast<Color>(2)` |

⚠️ `static_cast<Color>(8)` compiles, and gives a `Color` with no name. Check the range first when the number comes from outside.

**You can choose the integer type:** `enum Color : std::int8_t { ... };`. Only do it when size matters.

---

## 4. Printing and Reading Enums (lessons 13.4, 13.5)

### 4.1 Enum to text

C++ won't print an enumerator's name for you. Write a function with a `switch`:

```cpp
#include <iostream>
#include <string_view>

enum Color
{
    red,
    green,
    blue,
};

constexpr std::string_view getColorName(Color color)
{
    switch (color)
    {
    case red:   return "red";
    case green: return "green";
    case blue:  return "blue";
    default:    return "???";
    }
}

// Teach std::cout about Color
std::ostream& operator<<(std::ostream& out, Color color)
{
    return out << getColorName(color);
}

int main()
{
    Color shirt { blue };
    std::cout << "Your shirt is " << shirt << '\n';
    return 0;
}
```

```text
Your shirt is blue
```

Returning a `std::string_view` is safe here, because string literals last for the whole program.

### 4.2 Overloading `operator<<`

**Operators can be overloaded like functions.** `std::cout << shirt` calls `operator<<(std::cout, shirt)`. The parts:

| Part | Why |
|---|---|
| `std::ostream& out` | `std::cout` is a `std::ostream`. By reference, since streams can't be copied |
| `Color color` | what to print. For a struct, use `const T&` |
| returns `out` | so that `<<` can be chained |

**Use `out` inside, not `std::cout`**, so it also works for files and `std::cerr`.

This pattern works for any type you make. Learn it by heart.

### 4.3 Text to enum

Compare with each name, and return an `std::optional` for "no match":

```cpp
#include <iostream>
#include <optional>
#include <string_view>

enum Pet { cat, dog, pig };

constexpr std::optional<Pet> getPetFromString(std::string_view text)
{
    if (text == "cat") return cat;
    if (text == "dog") return dog;
    if (text == "pig") return pig;
    return {};
}

int main()
{
    std::cout << getPetFromString("dog").has_value() << '\n';
    std::cout << getPetFromString("fish").has_value() << '\n';
    return 0;
}
```

```text
1
0
```

(`if` and not `switch`, because `switch` can't work on strings.)

You can also overload `operator>>`: take `std::istream& in` and `Pet& pet` (a **non-const reference**, as it's written to), read a string, set `pet`, and return `in`. On bad input, call `in.setstate(std::ios_base::failbit)`, so your type fails the same way `int` does.

---

## 5. Scoped Enumerations: `enum class` (lesson 13.6)

```cpp
#include <iostream>

enum class Color { red, blue };
enum class Feeling { happy, blue };             // no clash

int main()
{
    Color shirt { Color::blue };                // the prefix is required

    if (shirt == Color::blue)
        std::cout << "blue shirt\n";

    // std::cout << shirt;                      // error: no automatic conversion
    std::cout << static_cast<int>(shirt) << '\n';
    return 0;
}
```

```text
blue shirt
1
```

| | `enum` | `enum class` |
|---|---|---|
| Enumerators go in | the surrounding scope | their own: `Color::blue` |
| Converts to integer | automatically | only with `static_cast` |
| Compare with a different enum | allowed, compares the numbers | **error** |

**Why the second and third rows matter:** with unscoped enums, `if (color == fruit)` compiles and may be true, because both are 1. `enum class` makes that an error.

**Best practice: prefer `enum class`.** *(It isn't a class, in spite of the keyword.)*

**In a long `switch`**, C++20 lets you drop the prefix:

```cpp
#include <string_view>

enum class Direction { north, east, south, west };

constexpr std::string_view getName(Direction d)
{
    using enum Direction;          // only inside this function
    switch (d)
    {
    case north: return "north";
    case east:  return "east";
    case south: return "south";
    case west:  return "west";
    }
    return "???";
}
```

**Leaving out `default` is useful here:** with `-Wall`, g++ warns if you add an enumerator later and forget its case.

---

## 6. Structs (lesson 13.7)

**A struct groups several variables under one name:**

```cpp
#include <iostream>
#include <string>

struct Employee
{
    std::string name {};
    int id {};
    double wage {};
};

int main()
{
    Employee joe {};               // one Employee object, with its own three members
    joe.name = "Joe";
    joe.id = 14;
    joe.wage = 24.5;

    Employee kim { "Kim", 15, 30.0 };

    std::cout << joe.name << ' ' << joe.id << '\n';
    std::cout << (kim.wage > joe.wage ? kim.name : joe.name) << " earns more\n";
    return 0;
}
```

```text
Joe 14
Kim earns more
```

- The variables inside are **data members**. Each object has its own set.
- **`.`** selects a member: `joe.id`. It behaves exactly like an ordinary variable of that type.

---

## 7. Initializing Structs (lessons 13.8, 13.9)

### 7.1 Aggregate initialization

A struct with only plain data members is an **aggregate**. You can initialize it with a list, matched **in order**:

```cpp
#include <iostream>

struct Rect
{
    int x {};
    int y {};
    int width { 1 };
    int height { 1 };
};

void print(const Rect& r)
{
    std::cout << r.x << ' ' << r.y << ' ' << r.width << ' ' << r.height << '\n';
}

int main()
{
    Rect a { 5, 6, 10, 20 };            // all four
    Rect b { 5, 6 };                    // the rest use their defaults
    Rect c {};                          // all defaults
    Rect d { .x { 3 }, .height { 7 } }; // by name (C++20), in declared order
    Rect e { a };                       // a copy
    print(a);
    print(b);
    print(c);
    print(d);
    print(e);
    return 0;
}
```

```text
5 6 10 20
5 6 1 1
0 0 1 1
3 0 1 7
5 6 10 20
```

*(g++ with `-Wextra` may warn that a member is missing from a partial list, if that member has no default. With defaults on everything, it doesn't.)*

### 7.2 Default member initializers

`int width { 1 };` in the struct is the value used when the list doesn't supply one. **Give every member a default**, if only `{}`.

**What a member gets, in order of preference:**

1. the value from the initializer list
2. its default member initializer
3. if there's a list but neither of those, it's value-initialized (0)
4. ⚠️ with **no list and no default**, garbage: `Rect r;` with plain `int x;`

**So write `Rect r {};`, with braces, and give members defaults.** Either one is enough to avoid case 4.

### 7.3 Points to note

- **Add new members at the end.** In the middle, every existing list shifts by one, often without an error.
- **Designated initializers** (`.x { 3 }`) avoid that, and must follow the declaration order.
- You can assign a list too: `joe = { "Joe", 14, 26.0 };`.
- **`const` structs** must be initialized, and then none of their members can change.
- Some prefer to write the type on the right when there's no name: `Rect { 1, 2 }`.

---

## 8. Structs and Functions (lesson 13.10)

**Pass by `const` reference. Return by value.**

```cpp
#include <iostream>

struct Point3d
{
    double x { 0.0 };
    double y { 0.0 };
    double z { 0.0 };
};

bool isOrigin(const Point3d& p)
{
    return p.x == 0.0 && p.y == 0.0 && p.z == 0.0;
}

Point3d scale(const Point3d& p, double factor)
{
    return { p.x * factor, p.y * factor, p.z * factor };   // type known from the return type
}

int main()
{
    Point3d p { scale({ 1.0, 2.0, 3.0 }, 2.0) };           // a temporary as argument
    std::cout << p.x << ' ' << p.y << ' ' << p.z << '\n';
    std::cout << std::boolalpha << isOrigin(Point3d {}) << '\n';
    return 0;
}
```

```text
2 4 6
true
```

**One argument instead of many**, and adding a member doesn't change every function's parameter list.

**Returning a struct is how a function gives back several values.** Compare the out parameters of Chapter 12 §10. `return {};` returns one with all defaults.

---

## 9. More on Structs (lessons 13.11, 13.12)

### 9.1 Structs inside structs

```cpp
#include <iostream>
#include <string>

struct Date
{
    int year { 2000 };
    int month { 1 };
    int day { 1 };
};

struct Student
{
    std::string name {};
    Date enrolled {};
};

int main()
{
    Student s { "Ana", { 2024, 9, 3 } };        // nested list
    std::cout << s.name << ' ' << s.enrolled.year << '\n';
    return 0;
}
```

```text
Ana 2024
```

### 9.2 Members should own their data

⚠️ **Prefer `std::string` to `std::string_view` for a member.** A view member can outlive the text it looks at:

```cpp
#include <string>
#include <string_view>

struct Owner  { std::string name {}; };          // keeps its own copy: safe
struct Viewer { std::string_view name {}; };     // depends on somebody else's string

std::string readName();                          // returns a temporary

void test()
{
    Owner o { readName() };        // fine
    Viewer v { readName() };       // the temporary is destroyed: v.name dangles
}
```

The same goes for reference and pointer members. (`std::string_view` is right for *parameters*, and wrong for most *members*.)

### 9.3 Size and padding

**A struct can be bigger than its members added up**, because the compiler leaves gaps (**padding**) so that each member sits at a convenient address:

```cpp
#include <iostream>

struct Mixed  { short a {}; int b {}; short c {}; };
struct Sorted { int b {}; short a {}; short c {}; };

int main()
{
    std::cout << sizeof(Mixed) << ' ' << sizeof(Sorted) << '\n';
    return 0;
}
```

```text
12 8
```

Listing members from largest to smallest reduces it. The compiler can't reorder them for you. It only matters when you have very many objects.

### 9.4 `.` and `->`

| You have | Use | Example |
|---|---|---|
| an object | `.` | `joe.id` |
| a reference | `.` | `ref.id` |
| a **pointer** | **`->`** | `ptr->id`, short for `(*ptr).id` |

The brackets in `(*ptr).id` are needed because `.` binds more tightly than `*`. Use `->` and avoid the question.

You can chain them: `ptr->enrolled.year` is a pointer, then a member that's an object.

---

## 10. Class Templates (lessons 13.13, 13.14)

### 10.1 A template for types

[Chapter 11](../Chapter%2011/Chapter%2011%20-%20Function%20Overloading%20and%20Function%20Templates%20-%20Study%20Guide.md) wrote one function for many types. The same works for structs:

```cpp
#include <iostream>

template <typename T>
struct Pair
{
    T first {};
    T second {};
};

template <typename T>
constexpr T larger(const Pair<T>& p)          // works for any Pair
{
    return (p.first < p.second) ? p.second : p.first;
}

int main()
{
    Pair<int> scores { 5, 6 };                // T is int
    Pair<double> prices { 1.2, 3.4 };         // T is double
    std::cout << larger(scores) << ' ' << larger(prices) << '\n';
    return 0;
}
```

```text
6 3.4
```

- `Pair` is a template. **`Pair<int>` is a type**, made by the compiler the first time you use it.
- For members of different types: `template <typename T, typename U> struct Pair { T first {}; U second {}; };`
- **`std::pair<int, std::string>`**, in `<utility>`, is the library's version. Use it instead of writing your own.
- **Put class templates in headers, in full**, for the reason in Chapter 11 §10.

**You'll use these constantly:** `std::vector<int>`, `std::array<double, 5>` and `std::optional<int>` are all class templates.

### 10.2 CTAD: leaving out the types

```cpp
#include <utility>

std::pair<int, int> p1 { 1, 2 };       // types written out
std::pair p2 { 1, 2 };                 // deduced: std::pair<int, int>
std::pair p3 { 1, 2.5 };               // deduced: std::pair<int, double>
```

This is **class template argument deduction**. All or nothing: write every template argument, or no `< >` at all.

**It doesn't work for:**

- **Function parameters.** `void print(std::pair p)` is an error. Write the types, or make the function a template.
- **Default member initializers.** In a struct, write `std::pair<int, int> p { 1, 2 };`.

*(In C++17, your own aggregate templates also need a **deduction guide**, a line telling the compiler how to deduce. C++20 makes them automatically.)*

---

## 11. Alias Templates (lesson 13.15)

An alias can be a template as well:

```cpp
#include <iostream>
#include <utility>

template <typename T>
using Coord = std::pair<T, T>;       // both members have the same type

template <typename T>
void print(const Coord<T>& c)
{
    std::cout << c.first << ' ' << c.second << '\n';
}

int main()
{
    Coord<int> a { 1, 2 };
    print(a);
    return 0;
}
```

```text
1 2
```

It has to be defined at file or class scope, not in a function. As ever, an alias isn't a new type.

---

## 12. Using a Language Reference

LearnCpp teaches in order. **[cppreference.com](https://en.cppreference.com/)** answers "what exactly does this do?" It's precise and dense, so go in with a question.

**How to read a page:**

1. The **header** needed is at the top.
2. The **signatures**, numbered. `(since C++17)` tells you which version has it.
3. **Parameters** and **return value**. Often all you need.
4. The **example** at the bottom. Many people start there.

**Check that you're on the C++ page**, since the site also covers C.

---

## 13. Common Mistakes

| Mistake | Result | Fix |
|---|---|---|
| Missing `;` after `}` in a type definition | an error on the next line | add it |
| Two unscoped enums sharing a name | redefinition | `enum class` |
| `Color c { 2 };` with an unscoped enum | error | `static_cast<Color>(2)`, after a range check |
| Printing an `enum class` directly | a very long error | `static_cast<int>`, or write `operator<<` |
| `case blue:` with an `enum class` | not declared | `Color::blue`, or `using enum` |
| `Employee joe;` with no defaults | garbage members | `Employee joe {};` |
| New member added in the middle | lists fill the wrong members | add at the end |
| `ptr.id` | error | `ptr->id` |
| `std::string_view` member | may dangle | `std::string` |
| Struct passed by value | needless copy | `const T&` |
| `operator<<` that returns `void` | can't be chained | return `out` |
| `operator<<` that uses `std::cout` inside | ignores the given stream | use `out` |

---

## 14. Key Takeaways

- **Enum: one value from a list. Struct: several values as one.**
- Prefer **`enum class`**: no name clashes, no accidental conversions.
- Make 0 the default enumerator.
- Print a type of your own by overloading `operator<<`, and return the stream.
- Give every struct member a default value, and create objects with `{}`.
- Structs go **in by `const&`, out by value**.
- Members should own their data.
- `.` for objects and references, `->` for pointers.
- A **class template** generates types. `Pair` is the pattern and `Pair<int>` is a type.
- Put type definitions in headers, with guards.

---

## 15. Glossary

| Term | Definition |
|---|---|
| **Aggregate** | A type with plain data members that can be initialized with a list |
| **Aggregate initialization** | Initializing members in order from a `{ }` list |
| **Alias template** | A type alias with template parameters |
| **Class template** | A pattern for generating class types |
| **CTAD** | Class template argument deduction: `std::pair p { 1, 2 };` |
| **Data member** | A variable that's part of a struct or class |
| **Deduction guide** | Tells the compiler how to do CTAD |
| **Default member initializer** | A value given to a member in the type definition |
| **Designated initializer** | `.member { value }` (C++20) |
| **Enumerator** | One of the named values of an enumeration |
| **Enumeration** | A type whose values are named constants |
| **Member selection** | `.` and `->` |
| **Operator overloading** | Defining an operator for your own types |
| **Padding** | Unused bytes added for alignment |
| **Program-defined type** | A type you create |
| **Scoped enumeration** | `enum class` |
| **Struct** | A type that groups variables |
| **Underlying type** | The integer type an enum is stored as |
| **Unscoped enumeration** | Plain `enum` |

---

## 16. Questions to Test Your Understanding

1. Enum, struct or neither? (a) a traffic light's state (b) a book's title, author and year (c) a person's age (d) which of north, south, east or west (e) a GPS position

   <details>
   <summary>Answer</summary>

   (a) enum (b) struct (c) neither: an `int` (d) enum (e) struct of two `double`s

   </details>

2. What are the values? `enum Level { low = 1, medium, high = 10, extreme, off = 0, idle };`

   <details>
   <summary>Answer</summary>

   `low` 1, `medium` 2, `high` 10, `extreme` 11, `off` 0, `idle` **1**. So `idle` and `low` are equal, which is probably a mistake.

   </details>

3. Which lines are errors?

   ```
   enum class Fruit { apple, pear };
   Fruit a { apple };                   // A
   Fruit b { Fruit::pear };             // B
   int c { Fruit::apple };              // C
   int d { static_cast<int>(b) };       // D
   std::cout << b;                      // E
   ```

   <details>
   <summary>Answer</summary>

   **A**: needs `Fruit::apple`. **C** and **E**: a scoped enum doesn't convert to an integer by itself. B and D are fine.

   </details>

4. Give the members' values.

   ```cpp
   struct Box
   {
       int width { 5 };
       int height {};
       int depth { 2 };
   };

   Box a {};
   Box b { 1 };
   Box c { 1, 2, 3 };
   Box d { .height { 9 } };
   ```

   <details>
   <summary>Answer</summary>

   `a`: 5, 0, 2. `b`: 1, 0, 2. `c`: 1, 2, 3. `d`: 5, 9, 2.

   </details>

5. Write `operator<<` for `struct Point { int x {}; int y {}; };`, so that it prints `(3, 4)`.

   <details>
   <summary>Answer</summary>

   ```cpp
   #include <iostream>

   struct Point { int x {}; int y {}; };

   std::ostream& operator<<(std::ostream& out, const Point& p)
   {
       return out << '(' << p.x << ", " << p.y << ')';
   }

   int main()
   {
       std::cout << Point { 3, 4 } << '\n';
       return 0;
   }
   ```

   ```text
   (3, 4)
   ```

   </details>

6. `Employee* p { &joe };`. Write two ways to set the wage to 40. Which is better? Why are the parentheses needed in the other?

   <details>
   <summary>Answer</summary>

   `p->wage = 40.0;` is better. `(*p).wage = 40.0;` is the same thing. Without the parentheses, `*p.wage` means `*(p.wage)`, because `.` has higher precedence, and `p` is a pointer, with no members.

   </details>

7. What's the danger here?

   ```cpp
   #include <string>
   #include <string_view>

   struct Tag { std::string_view text {}; };

   Tag makeTag(int n)
   {
       std::string s { "tag" + std::to_string(n) };
       return Tag { s };
   }
   ```

   <details>
   <summary>Answer</summary>

   The returned `Tag` views `s`, which is destroyed when the function ends, so `text` **dangles**. Make the member a `std::string`, and it will hold its own copy.

   </details>

8. How should each be passed, for reading only? (a) an `enum class` (b) `std::string_view` (c) a struct with one `int` (d) a struct with a string and three `double`s (e) an `int` that might not be there

   <details>
   <summary>Answer</summary>

   (a) by value (b) by value (c) `const&`: small now, but it's likely to grow (d) `const&` (e) `const int*`, with null meaning "none", or `std::optional<int>`, or an overload

   </details>

9. What's the difference between `Pair` and `Pair<int>`? Why does `std::pair p { 1, 2 };` work, but `void f(std::pair p)` doesn't?

   <details>
   <summary>Answer</summary>

   `Pair` is a **template** and `Pair<int>` is a **type** generated from it. An object needs a type.

   With an initializer, the compiler can deduce the arguments (CTAD). A function parameter has no initializer when the function is compiled, so there's nothing to deduce from.

   </details>

10. Why does the bank account return `TransactionResult` instead of `bool`?

    <details>
    <summary>Answer</summary>

    There's more than one way to fail: `invalidAmount` and `insufficientFunds`. A `bool` can't say which. An `int` code could, but nobody remembers what 2 means, and any `int` would be accepted. An `enum class` gives each outcome a name and lets nothing else in.

    </details>

---

## 17. Practice Ideas for Your Own Files

1. An `enum class` for months or weekdays, with `getName`, `operator<<`, and a `next` function that wraps round.
2. A `Fraction` struct, with `readFraction()` returning by value and `multiply(const Fraction&, const Fraction&)`. You'll turn it into a class in Chapter 14.
3. The chapter quiz: a `Monster` struct with a type (enum), a name and health, and a function to print it. Then a `Triad<T>` template with three members.
4. Rewrite an earlier program that passes three or more related values, using a struct.
5. Look up `std::string::find` on cppreference, and work out what it returns when nothing is found.

---

## 18. Where This Goes Next

- **[Chapter 8](../Chapter%208/Chapter%208%20-%20Control%20Flow%20-%20Study%20Guide.md)**: `switch`, the natural partner of an enum.
- **[Chapter 12](../Chapter%2012/Chapter%2012%20-%20References%20and%20Pointers%20-%20Study%20Guide.md)**: `const&`, pointers and `std::optional`, all used here.
- **[Chapter 14](../Chapter%2014/Chapter%2014%20-%20Introduction%20to%20Classes%20-%20Study%20Guide.md)**: next. Nothing stops anyone setting a `Fraction`'s denominator to 0. Classes do.
- **[Chapter 15](../Chapter%2015/Chapter%2015%20-%20More%20on%20Classes%20-%20Study%20Guide.md)**: enums nested in classes, and class templates with member functions.
- **[Week 3 build](../Weekly%20Practice%20Builds/week3_bank_account/main.cpp)**: `TransactionResult`.
- **Chapter 16** (Week 4): `std::vector`, the class template you'll use most.

---

*End of Chapter 13. An enum gives names to a set of choices and a struct gives one name to a group of values, and between them your code starts to talk about its subject instead of about ints. Prefer `enum class`, give every member a default, pass by `const` reference, return by value. What a struct can't do is protect itself from bad values, and that's what the next chapter is for.*
