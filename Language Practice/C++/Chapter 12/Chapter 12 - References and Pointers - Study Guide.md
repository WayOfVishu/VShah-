# LearnCpp: Modern C++
## Chapter 12 — Compound Types: References and Pointers
**Source:** [learncpp.com, Chapter 12](https://www.learncpp.com/#Chapter12), lessons 12.1 to 12.15 and the chapter quiz
**In the plan:** lessons 12.1 to 12.6 on Friday, January 8 (Week 2), and 12.7 to the end on Monday, January 11 (Week 3) ([Learning Plan](../Learning%20Plan.md))

---

**Until now, every variable has been its own separate box. This chapter is about reaching a box that already exists, from somewhere else.** There are two ways:

| | Reference (`int&`) | Pointer (`int*`) |
|---|---|---|
| **What it is** | another **name** for an object | an object that **holds an address** |
| **Must be initialized?** | yes | no, but always do it |
| **Can be pointed at something else later?** | no | yes |
| **Can refer to nothing?** | no | yes: `nullptr` |
| **How to reach the object** | just use the name | `*ptr` |
| **Is it an object itself?** | no | yes |

**Prefer a reference. Use a pointer when you need "nothing" or need to change what it refers to.** That table is most of the answer to the Week 3 checkpoint: *can you explain references vs. pointers?*

| § | Topic | Lessons |
|---|---|---|
| **§1** | Compound types, lvalues and rvalues | 12.1–12.2 |
| **§2–§3** | References, and references to `const` | 12.3–12.4 |
| **§4** | **Passing by reference** | 12.5–12.6 |
| **§5–§7** | Pointers, null pointers, pointers and `const` | 12.7–12.9 |
| **§8** | Passing by address | 12.10–12.11 |
| **§9** | Returning references and pointers | 12.12 |
| **§10–§12** | Out parameters, `auto`, `std::optional` | 12.13–12.15 |

**If you're short of time, know §4 cold.** `const std::string&` and friends are in nearly every function from here on.

**One danger covers the whole chapter: dangling.** A reference or pointer to an object that's gone is undefined behavior, and the compiler usually can't tell.

**About this guide.** Written in its own words with its own examples. Programs were compiled with g++ 13.2 (`-std=c++20 -Wall -Wextra`), and the outputs shown are real. Points beyond the lessons are marked *(context)*.

---

## 1. Compound Types and Value Categories (lessons 12.1, 12.2)

### 1.1 Compound types

**Fundamental types** are built in: `int`, `double`, `bool`, `char`. **Compound types** are made from other types: functions, references, pointers, arrays, enums, structs and classes. This chapter and the next three are all about them.

### 1.2 Lvalues and rvalues

Every expression has a type and a **value category**. That's the property that decides which references can bind to it.

| | **lvalue** | **rvalue** |
|---|---|---|
| **It is** | an identifiable object | a value, with no lasting home |
| **Lives** | beyond the expression | only during the expression |
| **Examples** | `x`, `ref`, `*ptr` | `5`, `x + 1`, a function call that returns by value |
| **Left side of `=`?** | yes, if it isn't `const` | no |

**A rough test: can you take its address with `&`?** `&x` works. `&5` doesn't.

```cpp
// does not compile: an rvalue can't be assigned to
int x { 1 };
int main()
{
    x + 1 = 5;
}
```

An lvalue is converted to an rvalue wherever a value is wanted, which is why `x = y` works. It never goes the other way.

- A **modifiable lvalue** can be changed. A `const` variable is a **non-modifiable lvalue**.
- A string literal such as `"hi"` is an lvalue, unlike other literals.

---

## 2. Lvalue References (lesson 12.3)

### 2.1 An alias

```cpp
#include <iostream>

int main()
{
    int score { 5 };
    int& ref { score };        // ref is another name for score

    ref = 6;                   // changes score
    ++score;                   // changes what ref sees

    std::cout << score << ' ' << ref << '\n';
    return 0;
}
```

```text
7 7
```

**Put the `&` next to the type:** `int& ref`. In a type, `&` means "reference to". It has nothing to do with bitwise AND or taking an address.

### 2.2 The rules

| Rule | Why |
|---|---|
| **Must be initialized** | it has to be a name for *something* |
| **Can't be reseated** | it refers to the same object for good |
| **Binds only to a modifiable lvalue** | not to a `const`, not to a literal |
| **The type must match** | no conversions: `double&` can't bind to an `int` |

⚠️ **Assigning to a reference doesn't reseat it.** It assigns to the object:

```cpp
#include <iostream>

int main()
{
    int x { 5 };
    int y { 6 };
    int& ref { x };
    ref = y;                   // x = y, not "refer to y"

    y = 100;
    std::cout << x << ' ' << ref << '\n';
    return 0;
}
```

```text
6 6
```

### 2.3 Dangling references

References and what they refer to have separate lifetimes. If the object is destroyed first, the reference is **dangling**, and using it is undefined behavior. A reference being destroyed does nothing to the object.

**A reference isn't an object.** It may take no memory at all, so there are no references to references, and no arrays of them.

---

## 3. References to `const` (lesson 12.4)

```cpp
const int limit { 10 };
const int& ref1 { limit };      // needed: limit is const

int x { 5 };
const int& ref2 { x };          // allowed: read-only view of x
const int& ref3 { 5 };          // allowed: even a literal
```

**`const T&` means "I won't change it through this name".** The object itself might not be `const`: `x = 6;` still works, and `ref2` then reads 6.

**What binds to what:**

| | modifiable lvalue | `const` lvalue | rvalue (temporary) |
|---|---|---|---|
| **`T&`** | ✓ | ✗ | ✗ |
| **`const T&`** | ✓ | ✓ | ✓ |

**That last row is why `const T&` is so useful for parameters.** It accepts anything.

**Two details:**

- Binding directly to a temporary **extends the temporary's life** to match the reference. This doesn't work through a function's return value.
- ⚠️ **If the types differ, the reference binds to a converted copy.** Here `ref` never sees the change:

```cpp
#include <iostream>

int main()
{
    short bombs { 1 };
    const int& ref { bombs };      // a temporary int, copied from bombs
    --bombs;
    std::cout << bombs << ' ' << ref << '\n';
    return 0;
}
```

```text
0 1
```

---

## 4. Pass by Reference (lessons 12.5, 12.6)

### 4.1 Why

Pass by value makes a copy. That's cheap for an `int`, but copying a `std::string` or a big object is slow, and pointless if you only want to read it. **A reference parameter binds to the caller's object, so nothing is copied.**

### 4.2 Three ways to take a parameter

```cpp
#include <iostream>
#include <string>

void byValue(int x)              { x = 99; }        // changes its own copy
void byReference(int& x)         { x = 99; }        // changes the caller's
void byConstReference(const std::string& s)         // reads, no copy
{
    std::cout << s << '\n';
}

int main()
{
    int a { 1 };
    byValue(a);
    std::cout << a << '\n';
    byReference(a);
    std::cout << a << '\n';
    byConstReference("a temporary is fine too");
    return 0;
}
```

```text
1
99
a temporary is fine too
```

⚠️ **`T&` accepts only modifiable lvalues.** `byReference(5)` is an error, and so is passing a `const` variable. That's a good reason to use `const T&` whenever you aren't changing the argument.

### 4.3 Which to use

| Situation | Write |
|---|---|
| Fundamental type or enum, read only | **by value**: `int x` |
| Class type (`std::string`, `std::vector`, your structs), read only | **`const T&`** |
| Read-only text | **`std::string_view`**, by value |
| The function must **change** the caller's object | `T&` |
| Not sure | `const T&` |

**Why not use `const int&` everywhere?** Reading through a reference takes an extra step, and the compiler can optimize a plain value better. A rule of thumb: cheap to copy means no bigger than two addresses (16 bytes) with no setup work.

**Your [Week 2 build](../Weekly%20Practice%20Builds/week2_guessing_game/game.h) asks:** `playRound(const GameSettings& settings, int& wins)`, why is one `const&` and the other a plain `&`? Because `settings` is a struct that's only read, so skip the copy and promise not to change it. `wins` has to be updated in the caller.

### 4.4 `std::string_view` or `const std::string&`?

**Prefer `std::string_view`.** It takes a `std::string`, a literal or another view, all without a copy. With `const std::string&`, passing a literal builds a temporary `std::string` first.

Use `const std::string&` when you'll pass it on to something that needs a real `std::string` or a C-style string.

---

## 5. Pointers (lesson 12.7)

### 5.1 Two operators

| Operator | Reads as | Does |
|---|---|---|
| **`&x`** | "address of x" | gives the memory address where `x` lives |
| **`*p`** | "what p points to" | **dereferences**: gives the object at that address |

They undo each other: `*(&x)` is `x`.

### 5.2 A pointer variable

**A pointer is an object whose value is an address:**

```cpp
#include <iostream>

int main()
{
    int x { 5 };
    int y { 50 };

    int* ptr { &x };           // ptr holds the address of x
    std::cout << *ptr << '\n'; // the value there

    *ptr = 6;                  // changes x
    std::cout << x << '\n';

    ptr = &y;                  // now ptr points to y
    std::cout << *ptr << '\n';
    return 0;
}
```

```text
5
6
50
```

**The picture:**

```
ptr                      x
┌──────────────┐        ┌───┐
│ address of x │ ─────► │ 5 │
└──────────────┘        └───┘
```

| You write | It means |
|---|---|
| `ptr` | the address |
| `*ptr` | the object it points to |
| `ptr = &y;` | point somewhere else |
| `*ptr = 6;` | change the object |

**That's the thing to get straight.** With a star you touch the object, without it you touch the pointer.

### 5.3 Declaring them

- **Star next to the type:** `int* ptr`.
- ⚠️ `int* a, b;` makes `a` a pointer and `b` a plain `int`. Another reason to declare one per line.
- **The types must match:** an `int*` points to an `int`, not to a `double`.
- **You can't use a number as an address:** `int* p { 5 };` is an error.

**The `*` has three meanings** depending on where it is: multiplication (`a * b`), a pointer type (`int* p`), and dereference (`*p`).

### 5.4 Bad pointers

| Kind | Holds | Dereferencing it |
|---|---|---|
| **Wild** | garbage: never initialized | undefined behavior |
| **Dangling** | the address of an object that's gone | undefined behavior |
| **Null** | nothing (§6) | undefined behavior |

**All pointers are the same size** whatever they point to: 8 bytes on a 64-bit system. They're all just addresses.

*(These are "raw" or "dumb" pointers. Smart pointers, which clean up after themselves, are in Chapter 22.)*

---

## 6. Null Pointers (lesson 12.8)

**A null pointer points to nothing**, and unlike the other bad pointers you can test for it:

```cpp
#include <iostream>

void report(const int* ptr)
{
    if (ptr)                              // true if not null
        std::cout << "value: " << *ptr << '\n';
    else
        std::cout << "nothing there\n";
}

int main()
{
    int x { 5 };
    int* p {};                            // value-initialized: null
    report(p);
    p = &x;
    report(p);
    p = nullptr;                          // back to null
    report(p);
    return 0;
}
```

```text
nothing there
value: 5
nothing there
```

- **`nullptr`** is the literal for it. `int* p {};` also gives null.
- **Avoid `0` and `NULL`**, the older ways. They can be mistaken for the integer 0 when choosing an overload.
- **Dereferencing null usually crashes the program.** That's a segmentation fault, and it's one of the easier bugs to find.

⚠️ **You can't test for dangling.** `if (ptr)` only tells you it isn't null. So keep to this rule: **a pointer either points to a valid object or is `nullptr`.** Then the null test is enough. Nothing sets it to null for you when the object dies.

---

## 7. Pointers and `const` (lesson 12.9)

**Two things could be constant:** the object pointed to, or the pointer.

| Declaration | Change `*ptr`? | Change `ptr`? | Name |
|---|---|---|---|
| `int* ptr` | ✓ | ✓ | |
| `const int* ptr` | ✗ | ✓ | pointer to const |
| `int* const ptr` | ✓ | ✗ | const pointer |
| `const int* const ptr` | ✗ | ✗ | const pointer to const |

**Read it from right to left:** `int* const ptr` is "`ptr` is a **const pointer** to **int**". `const int* ptr` is "`ptr` is a **pointer** to **int const**".

**Or look at the star:** `const` before it protects the object, and `const` after it protects the pointer.

- A plain `int*` can't point to a `const int`. A `const int*` can point to either.
- As with references, "pointer to const" only means you can't change it *through this pointer*.

---

## 8. Pass by Address (lessons 12.10, 12.11)

### 8.1 How it works

The caller passes an address, and the function dereferences it:

```cpp
#include <iostream>

void addOne(int* ptr)
{
    if (!ptr)                    // callers can pass null, so check
        return;
    ++*ptr;
}

int main()
{
    int x { 5 };
    addOne(&x);                  // the & is visible here
    addOne(nullptr);             // safe
    std::cout << x << '\n';
    return 0;
}
```

```text
6
```

Like a reference, it copies no object. Use **`const T*`** if the function only reads.

**Prefer pass by reference.** It can't be null, takes temporaries, and has no stars. The usual saying: *pass by reference when you can, by address when you must.*

**When is it right?** When "no object" is a sensible argument, though an overload is often neater. You'll also see it with arrays and in older or C-style code.

### 8.2 The pointer itself is copied

```cpp
#include <iostream>

void clearCopy(int* p)       { p = nullptr; }     // changes the function's own copy
void clearReal(int*& p)      { p = nullptr; }     // reference to a pointer

int main()
{
    int x { 5 };
    int* ptr { &x };
    clearCopy(ptr);
    std::cout << (ptr ? "still set" : "null") << '\n';
    clearReal(ptr);
    std::cout << (ptr ? "still set" : "null") << '\n';
    return 0;
}
```

```text
still set
null
```

**Changing `*p` reaches the caller. Changing `p` doesn't**, unless it's `int*&`.

*(There really is only pass by value, says 12.11. Passing by address copies an address, and references are usually built from addresses by the compiler.)*

---

## 9. Return by Reference and by Address (lesson 12.12)

### 9.1 The one rule

**What you return a reference to must outlive the function.** Never return a reference to a local variable:

```cpp
// undefined behavior: name is destroyed when the function ends
#include <string>

const std::string& makeName()
{
    const std::string name { "Kai" };
    return name;                       // g++ warns: reference to local variable
}
```

**Safe things to return by reference:**

- a parameter that came in by reference (the caller owns it)
- a member of an object the caller has (Chapter 14)
- something with static duration

```cpp
#include <iostream>
#include <string>

const std::string& firstAlphabetical(const std::string& a, const std::string& b)
{
    return (a < b) ? a : b;            // the caller's own strings: fine
}

int main()
{
    std::string x { "pear" };
    std::string y { "apple" };
    std::cout << firstAlphabetical(x, y) << '\n';
    return 0;
}
```

```text
apple
```

### 9.2 Details

- **If the caller stores it in a plain variable, it's copied:** `std::string s { firstAlphabetical(x, y) };`. To avoid that, use `const std::string&`.
- ⚠️ A `const T&` parameter can bind to a temporary. Return that and keep it, and it's dangling. Use the result at once, or copy it.
- **Returning a non-const reference lets the caller modify the original**, as in `max(a, b) = 7;`.
- **Avoid returning references to non-const `static` locals.** Every call gives the same object, so two results that look separate aren't.

### 9.3 Return by address

The same, with a pointer, and the same lifetime rule. Its one advantage is that it can return `nullptr` for "not found". The caller must remember to check. **Prefer a reference unless you need null.**

---

## 10. In and Out Parameters (lesson 12.13)

| Kind | Purpose | Typical form |
|---|---|---|
| **In** | gives the function something to read | by value, or `const T&` |
| **Out** | the function writes a result into it | `T&` |
| **In-out** | read, and then changed | `T&` |

**Avoid out parameters where you can.** They need a variable set up in advance, can't be used inside an expression, and **the call doesn't show that anything changes**: `getSinCos(degrees, s, c)`.

**Return a value instead.** If there are several results, return a struct (Chapter 13).

**Good uses:** `std::cin >> x` is an in-out parameter for the stream and an out parameter for `x`. Updating something the caller owns, like `wins`, is another.

---

## 11. `auto` with References, Pointers and `const` (lesson 12.14)

`auto` drops references, and drops **top-level** `const`. Pointers stay.

- **Top-level `const`** applies to the object itself: `const int x`, `int* const p`.
- **Low-level `const`** applies to what's pointed or referred to: `const int* p`, `const int& r`.

| Initializer's type | `auto` gives | To keep it |
|---|---|---|
| `const int` | `int` | `const auto` |
| `int&` | `int` (**a copy**) | `auto&` |
| `const std::string&` | `std::string` (**a copy**) | `const auto&` |
| `int*` | `int*` | `auto` or `auto*` |
| `const int*` | `const int*` | same |

⚠️ **The surprise is the copy:**

```cpp
#include <iostream>
#include <string>

std::string g_title { "Draft" };            // global only to keep this short
std::string& getTitle() { return g_title; }

int main()
{
    auto copy { getTitle() };               // std::string, a separate copy
    auto& ref { getTitle() };               // std::string&

    copy = "Changed copy";
    std::cout << g_title << '\n';
    ref = "Changed original";
    std::cout << g_title << '\n';
    return 0;
}
```

```text
Draft
Changed original
```

**Write `const auto&` or `auto&` when that's what you mean**, even if it would have worked anyway. **`auto*`** makes it clear you expect a pointer, and is an error if you don't get one.

---

## 12. `std::optional` (lesson 12.15)

**"A value, or nothing."** It fixes the sentinel problem from [Chapter 9 §4.3](../Chapter%209/Chapter%209%20-%20Error%20Detection%20and%20Handling%20-%20Study%20Guide.md):

```cpp
#include <iostream>
#include <optional>

std::optional<int> divide(int x, int y)
{
    if (y == 0)
        return {};                 // nothing (std::nullopt works too)
    return x / y;                  // converted to an optional holding the result
}

int main()
{
    std::optional<int> good { divide(20, 5) };
    if (good)
        std::cout << *good << '\n';

    std::optional<int> bad { divide(5, 0) };
    if (!bad)
        std::cout << "no result\n";
    std::cout << bad.value_or(-1) << '\n';
    return 0;
}
```

```text
4
no result
-1
```

| Code | Gives |
|---|---|
| `if (o)` or `o.has_value()` | is there a value? |
| `*o` | the value. ⚠️ Undefined behavior if there isn't one |
| `o.value()` | the value, or throws an exception |
| `o.value_or(x)` | the value, or `x` |

**It looks like a pointer but owns its value**, so nothing can dangle. It's the recommended way to return from a function that may fail. If the caller needs to know *why* it failed, use something else, such as an enum or an exception.

**For optional parameters**, overloading is usually better.

---

## 13. Common Mistakes

| Mistake | Result | Fix |
|---|---|---|
| Returning a reference or pointer to a local | dangling | return by value |
| `ref = y`, expecting to reseat | copies `y` into the object | use a pointer |
| Class type by value: `void f(std::string s)` | a copy at each call | `const std::string&` or `std::string_view` |
| `T&` parameter that's never changed | refuses literals and constants | `const T&` |
| `int* p;` | wild pointer | `int* p {};` |
| Dereferencing without a null check | crash | `if (p)` |
| `int* a, b;` | `b` is an `int` | one per line |
| `*ptr = &y` or `ptr = y` | type error | `ptr = &y` or `*ptr = y` |
| `auto x { refReturningFunction() }` | a copy | `auto&` or `const auto&` |
| `*opt` on an empty optional | undefined behavior | check first |
| Assuming non-null means valid | dangling pointers pass the test | set to `nullptr` when the object goes |

---

## 14. Key Takeaways

- A **reference** is another name for an object. It's fixed at creation and is never null.
- A **pointer** holds an address. It can change and can be null.
- `T&` binds to modifiable lvalues only. **`const T&` binds to anything.**
- **Fundamental types by value, class types by `const&`, text by `std::string_view`.** Use `T&` only to change the caller's object.
- `&x` takes an address. `*p` follows it.
- Always initialize pointers, to a real object or `nullptr`.
- `const` left of the star protects the object. To the right, it protects the pointer.
- Never return a reference or pointer to a local variable.
- Prefer returning a value to using out parameters.
- `auto` copies out of references, unless you add `&`.
- `std::optional` is the clean way to return "maybe nothing".

---

## 15. Glossary

| Term | Definition |
|---|---|
| **Address-of (`&x`)** | Gives the address of `x` |
| **Binding** | Attaching a reference to an object |
| **Compound type** | A type built from other types |
| **Const pointer** | A pointer that can't be made to point elsewhere: `int* const` |
| **Dangling** | Referring to an object that no longer exists |
| **Dereference (`*p`)** | Access the object a pointer points to |
| **Low-level const** | `const` on what's pointed or referred to |
| **Lvalue** | An expression for an identifiable object |
| **`nullptr`** | The null pointer literal |
| **Null pointer** | A pointer to nothing |
| **Out parameter** | One used to send a result back |
| **Pass by address** | Passing a pointer |
| **Pass by reference** | The parameter is another name for the argument |
| **Pointer** | An object that holds an address |
| **Pointer to const** | A pointer you can't change the object through: `const int*` |
| **Reference** | An alias for an existing object |
| **Rvalue** | An expression that's just a value |
| **Reseat** | Make a reference refer to something else. Not possible |
| **`std::optional`** | A value or nothing |
| **Top-level const** | `const` on the object itself |
| **Wild pointer** | An uninitialized one |

---

## 16. Questions to Test Your Understanding

1. What does this print?

   ```cpp
   #include <iostream>

   int main()
   {
       int x { 1 };
       int y { 2 };
       int& ref { x };
       std::cout << ref;
       ref = y;
       std::cout << x << ref;
       y = 9;
       std::cout << ref << '\n';
       return 0;
   }
   ```

   <details>
   <summary>Answer</summary>

   `1222`. `ref` is `x` throughout. `ref = y` copies 2 into `x`. Changing `y` afterwards has no effect on `x`.

   </details>

2. lvalue or rvalue? (a) `x` (b) `x + 0` (c) `42` (d) `*ptr` (e) `getName()`, returning `std::string` (f) `getName()`, returning `const std::string&`

   <details>
   <summary>Answer</summary>

   Lvalues: (a), (d), (f). Rvalues: (b), (c), (e).

   </details>

3. Which of these are errors?

   ```
   int x { 5 };
   const int c { 6 };
   int& a { x };           // A
   int& b { c };           // B
   int& d { 7 };           // C
   const int& e { 7 };     // D
   int& f;                 // E
   ```

   <details>
   <summary>Answer</summary>

   **B**: it would let you change a `const` through `b`. **C**: a non-const reference can't bind to an rvalue. **E**: not initialized. A and D are fine.

   </details>

4. Write the best parameter type for a function that: (a) prints an `int` (b) prints a `std::string` (c) doubles the caller's `double` (d) reads a big struct called `Config` (e) reads an enum called `Color`

   <details>
   <summary>Answer</summary>

   (a) `int` (b) `std::string_view`, or `const std::string&` (c) `double&` (d) `const Config&` (e) `Color`, by value

   </details>

5. What does this print?

   ```cpp
   #include <iostream>

   int main()
   {
       int a { 10 };
       int b { 20 };
       int* p { &a };
       *p = b;
       p = &b;
       *p = 30;
       std::cout << a << ' ' << b << ' ' << *p << '\n';
       return 0;
   }
   ```

   <details>
   <summary>Answer</summary>

   `20 30 30`. `*p = b` puts 20 into `a`. `p = &b` points `p` at `b`. `*p = 30` changes `b`.

   </details>

6. What's allowed for each? `const int* p1 { &x };`, `int* const p2 { &x };`. Try `*p = 1` and `p = &y`.

   <details>
   <summary>Answer</summary>

   | | `*p = 1` | `p = &y` |
   |---|---|---|
   | `p1`, pointer to const | ✗ | ✓ |
   | `p2`, const pointer | ✓ | ✗ |

   </details>

7. What's wrong, and why might it seem to work?

   ```cpp
   int* makeNumber()
   {
       int n { 42 };
       return &n;
   }
   ```

   <details>
   <summary>Answer</summary>

   `n` is destroyed when the function returns, so the pointer **dangles**. The memory may still contain 42 until something overwrites it, so a quick test can print the right answer. (g++ warns, and actually returns null here to make the bug more obvious.) Return the `int` by value.

   </details>

8. Give three differences between references and pointers, and one situation that needs a pointer.

   <details>
   <summary>Answer</summary>

   A reference must be initialized, can't be reseated, and can't be null. Pointers differ on all three. A pointer is also an object with its own address, and needs `*` to reach the target.

   **You need a pointer** when there may be no object, or when it must refer to different objects over time, such as "the currently selected account, if any".

   </details>

9. `void setToNull(int* p) { p = nullptr; }` doesn't affect the caller's pointer. Why? How do you fix it?

   <details>
   <summary>Answer</summary>

   The pointer is passed **by value**, so `p` is a copy of the address. Changing the copy leaves the caller's pointer alone. Take a reference to the pointer: `void setToNull(int*& p)`.

   </details>

10. `const std::string& getName();` exists. What's the type of `n` in `auto n { getName() };`, and does it copy? How would you avoid it?

    <details>
    <summary>Answer</summary>

    `std::string`: the reference is dropped, and then the `const`. It **does copy**. Use `const auto& n { getName() };`, as long as the string outlives `n`.

    </details>

11. A function returns the largest score, but there may be no scores. Compare returning -1, `int*` and `std::optional<int>`.

    <details>
    <summary>Answer</summary>

    - **-1** works only if scores can't be negative, and callers may forget to check.
    - **`int*`** can be null, but it must point to something that outlives the function, so not to a local.
    - **`std::optional<int>`** is best: it says "maybe nothing" in the type, holds its own value, and can't dangle.

    </details>

---

## 17. Practice Ideas for Your Own Files

1. Write `swapValues(int& a, int& b)`. Then write it with pointers. Compare the calls.
2. Print the addresses of a variable, a reference to it, and a by-value copy of it. Two match.
3. Take question 5 and draw boxes and arrows after each line. Do it for any pointer code that confuses you.
4. The chapter quiz: `sort2(int& lesser, int& greater)`, which swaps them if they're the wrong way round.
5. Rewrite your `readNumber` helper to return `std::optional<int>` for one attempt, with the retry loop outside it.

---

## 18. Where This Goes Next

- **[Chapter 5](../Chapter%205/Chapter%205%20-%20Constants%20and%20Strings%20-%20Study%20Guide.md)**: `std::string_view`, which can dangle in the same way.
- **[Chapter 11](../Chapter%2011/Chapter%2011%20-%20Function%20Overloading%20and%20Function%20Templates%20-%20Study%20Guide.md)**: add `const T&` to a template to avoid copying whatever `T` turns out to be.
- **[Chapter 13](../Chapter%2013/Chapter%2013%20-%20Enums%20and%20Structs%20-%20Study%20Guide.md)**: next. Structs are passed by `const&`, and `->` reaches a member through a pointer.
- **[Chapter 14](../Chapter%2014/Chapter%2014%20-%20Introduction%20to%20Classes%20-%20Study%20Guide.md)**: getters that return `const std::string&`.
- **[Chapter 15](../Chapter%2015/Chapter%2015%20-%20More%20on%20Classes%20-%20Study%20Guide.md)**: `this`, a pointer to the current object.
- **Chapters 19 and 22**: memory you allocate yourself, and smart pointers.

---

*End of Chapter 12. A reference is a second name for something, and a pointer is a note of where something lives. Both avoid copying and let a function change what belongs to its caller, and both go wrong in the same way, by outliving the thing they refer to. Default to `const T&`, use a pointer when "nothing" is a real possibility, and when in doubt, draw the boxes.*
