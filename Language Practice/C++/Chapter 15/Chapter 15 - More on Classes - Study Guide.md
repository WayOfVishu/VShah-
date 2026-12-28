# LearnCpp: Modern C++
## Chapter 15 — More on Classes
**Source:** [learncpp.com, Chapter 15](https://www.learncpp.com/#Chapter15), lessons 15.1 to 15.10 and the chapter quiz
**In the plan:** Friday, January 15, Week 3, with 15.10 marked *skim*. The bank account build is the next day ([Learning Plan](../Learning%20Plan.md))

---

**[Chapter 14](../Chapter%2014/Chapter%2014%20-%20Introduction%20to%20Classes%20-%20Study%20Guide.md) covered what a class is for. This one covers the rest of what you need to build one properly:** where the code goes, what happens when an object dies, and how to share things between objects.

| § | Topic | Lessons | Needed for Saturday's build? |
|---|---|---|---|
| **§1** | `this`, chaining | 15.1 | useful |
| **§2** | **Classes in `.h` and `.cpp` files** | 15.2 | **yes** |
| **§3** | Nested types | 15.3 | |
| **§4** | **Destructors** | 15.4 | not yet, but Week 4 |
| **§5** | Class templates with member functions | 15.5 | Week 4 |
| **§6** | **Static members** | 15.6–15.7 | **yes**: account IDs |
| **§7** | Friends | 15.8–15.9 | know when *not* to |
| **§8** | Ref qualifiers | 15.10 | skim |

**If you only have an hour before the build, read §2 and §6.** The [bank account](../Weekly%20Practice%20Builds/week3_bank_account/bank_account.h) splits its class over two files and gives each account a number from a `static inline` member.

**About this guide.** Written in its own words with its own examples. Programs were compiled with g++ 13.2 (`-std=c++20 -Wall -Wextra`), and the outputs shown are real. Points beyond the lessons are marked *(context)*.

---

## 1. The Hidden `this` Pointer (lesson 15.1)

### 1.1 How a member function knows its object

```cpp
#include <iostream>

class Simple
{
public:
    explicit Simple(int id) : m_id { id } { }

    int getId() const { return m_id; }             // the compiler reads this as...
    int getIdToo() const { return this->m_id; }    // ...this

private:
    int m_id {};
};

int main()
{
    Simple a { 1 };
    Simple b { 2 };
    std::cout << a.getId() << b.getId() << b.getIdToo() << '\n';
    return 0;
}
```

```text
122
```

**Every non-static member function has a hidden parameter called `this`: a pointer to the object it was called on.** In effect, `a.getId()` becomes `getId(&a)`.

So there's only one copy of the function, however many objects you make. *(And you now know what "passing 'const X' as 'this' argument discards qualifiers" is about.)*

**You rarely write `this->`.** The `m_` prefix already shows what's a member.

### 1.2 Returning `*this` to allow chaining

```cpp
#include <iostream>

class Calc
{
public:
    Calc& add(int value)  { m_value += value; return *this; }
    Calc& sub(int value)  { m_value -= value; return *this; }
    Calc& mult(int value) { m_value *= value; return *this; }

    int getValue() const { return m_value; }

private:
    int m_value {};
};

int main()
{
    Calc calc {};
    calc.add(5).sub(3).mult(4);              // ((0 + 5) - 3) * 4
    std::cout << calc.getValue() << '\n';
    return 0;
}
```

```text
8
```

`*this` is the object itself. Each call returns it **by reference**, so the next works on the same object. This is how `std::cout << a << b` works.

⚠️ Return `Calc`, without the `&`, and each call works on a copy. `calc` would end up as 5.

### 1.3 Resetting

`*this = {};` in a member function sets the object back to its default state. It needs a default constructor.

*(Why is `this` a pointer when it can never be null? Because it's older than references in C++.)*

---

## 2. Classes and Header Files (lesson 15.2)

### 2.1 The layout

| File | Contains |
|---|---|
| **`Date.h`** | the class definition: what members exist |
| **`Date.cpp`** | the bodies of the member functions |

```cpp
// file: Date.h
#ifndef DATE_H
#define DATE_H

class Date
{
public:
    Date(int year, int month, int day);         // declared here...

    int getYear() const { return m_year; }      // trivial: fine to leave in the class
    void print() const;

private:
    int m_year {};
    int m_month {};
    int m_day {};
};

#endif
```

```cpp
// file: Date.cpp
#include "Date.h"
#include <iostream>

Date::Date(int year, int month, int day)        // ...defined here
    : m_year { year }
    , m_month { month }
    , m_day { day }
{
}

void Date::print() const                        // const again
{
    std::cout << m_year << '-' << m_month << '-' << m_day << '\n';
}
```

```cpp
// file: main.cpp
#include "Date.h"

int main()
{
    const Date d { 2027, 1, 16 };
    d.print();
    return 0;
}
```

```text
2027-1-16
```

**What changes in the `.cpp`:**

- **`Date::`** in front of every name. Without it, you've written an unrelated ordinary function, and you get an error that `m_year` isn't declared, or a linker error.
- **Repeat `const`.** It's part of the function's type.
- **Repeat the member initializer list**, only here.
- **Don't repeat default arguments, `explicit` or `static`.** Those stay in the class definition.

⚠️ **Compile both files:** `g++ main.cpp Date.cpp`. Leave one out and you get "undefined reference to `Date::print() const`". (The [Weekly Builds](../Weekly%20Practice%20Builds/README.md) use CMake, which does that for you.)

### 2.2 Why it's allowed

- **The class definition** can be in many files, as types are partly exempt from the one definition rule. Each file needs it once, hence the header guard.
- **Functions defined inside the class** are implicitly `inline`, so they can be in many files as well.
- ⚠️ **Functions defined outside the class but in the header** aren't. Add `inline`, or you'll get "multiple definition" errors.

### 2.3 Why not put everything in the header?

It works, but any change to a function body recompiles every file that includes it, and the class is harder to read at a glance. **Trivial functions in the class, the rest in the `.cpp`.**

---

## 3. Nested Types (lesson 15.3)

**A type that only makes sense with a class can live inside it:**

```cpp
#include <iostream>

class Fruit
{
public:
    enum Type                      // nested. Unscoped is fine: the class is the scope
    {
        apple,
        banana,
        cherry,
    };

    explicit Fruit(Type type) : m_type { type } { }
    Type getType() const { return m_type; }
    bool isCherry() const { return m_type == cherry; }     // no prefix inside

private:
    Type m_type {};
};

int main()
{
    Fruit f { Fruit::apple };                              // prefix outside
    std::cout << std::boolalpha << (f.getType() == Fruit::apple) << ' '
              << f.isCherry() << '\n';
    return 0;
}
```

```text
true false
```

- **Define nested types at the top** of the class: they must come before they're used.
- `enum class` in a class works too, but then you'd write `Fruit::Type::apple`.
- **Type aliases** can be nested, as in `std::string::size_type`.
- A nested class **isn't inside an object** of the outer class. It has no `this` for it, though it can use the outer class's private members through an object it's given.

---

## 4. Destructors (lesson 15.4)

**A destructor runs automatically when an object is destroyed.** It's for cleaning up: closing a file, sending what's left, freeing memory.

```cpp
#include <iostream>

class Simple
{
public:
    explicit Simple(int id) : m_id { id }
    {
        std::cout << "make " << m_id << '\n';
    }

    ~Simple()                                  // tilde, no parameters, no return type
    {
        std::cout << "destroy " << m_id << '\n';
    }

private:
    int m_id {};
};

int main()
{
    Simple a { 1 };
    {
        Simple b { 2 };
        Simple c { 3 };
    }                                          // c, then b
    std::cout << "end of main\n";
    return 0;
}                                              // a
```

```text
make 1
make 2
make 3
destroy 3
destroy 2
end of main
destroy 1
```

- **One per class.** No arguments, so no overloads.
- **Last made, first destroyed**, within a scope.
- Members are still valid while it runs.
- **You don't call it yourself.**
- **If you don't write one, the compiler gives you an empty one.** That's right for most classes: a `std::string` member cleans itself up with its own destructor.

**The idea behind it is called RAII:** get a resource in the constructor and release it in the destructor, so that nobody can forget. It's how `std::string`, `std::vector` and `std::ofstream` work.

⚠️ **`std::exit()` doesn't destroy local variables**, so their destructors don't run. A crash or `std::abort()` runs none at all.

**You'll write a real one in Week 4**, for the [mini vector](../Weekly%20Practice%20Builds/README.md), which allocates its own memory.

---

## 5. Class Templates with Member Functions (lesson 15.5)

```cpp
#include <iostream>

template <typename T>
class Pair
{
public:
    Pair(const T& first, const T& second)
        : m_first { first }
        , m_second { second }
    {
    }

    const T& getFirst() const { return m_first; }
    bool isEqual(const Pair& other) const;          // Pair means Pair<T> in here

private:
    T m_first {};
    T m_second {};
};

template <typename T>                                // repeat the template line
bool Pair<T>::isEqual(const Pair& other) const       // Pair<T>:: and not Pair::
{
    return m_first == other.m_first && m_second == other.m_second;
}

int main()
{
    Pair p1 { 5, 6 };                                // CTAD: Pair<int>
    Pair p2 { 5, 6 };
    std::cout << std::boolalpha << p1.isEqual(p2) << '\n';
    return 0;
}
```

```text
true
```

- Inside the class, use `T` freely. **No `template` line is needed on functions defined there.**
- Outside, each function needs `template <typename T>` **and** `Pair<T>::`.
- Take parameters by `const T&`, since `T` might be expensive to copy.
- ⚠️ **Everything goes in the header**, including the functions outside the class, straight after it. A `.cpp` file doesn't work, for the reason in [Chapter 11 §10](../Chapter%2011/Chapter%2011%20-%20Function%20Overloading%20and%20Function%20Templates%20-%20Study%20Guide.md).

---

## 6. Static Members (lessons 15.6, 15.7)

### 6.1 One variable shared by all objects

```cpp
#include <iostream>

class Ticket
{
public:
    Ticket() : m_number { s_next++ } { }          // take the number, then move on

    int getNumber() const { return m_number; }
    static int getNext() { return s_next; }       // static member function

private:
    int m_number {};                              // each ticket has its own
    static inline int s_next { 100 };             // one, shared by all tickets
};

int main()
{
    std::cout << Ticket::getNext() << '\n';       // no object needed
    Ticket a {};
    Ticket b {};
    std::cout << a.getNumber() << ' ' << b.getNumber() << '\n';
    std::cout << Ticket::getNext() << '\n';
    return 0;
}
```

```text
100
100 101
102
```

| | Ordinary member `m_` | Static member `s_` |
|---|---|---|
| **How many** | one per object | **one in total** |
| **Exists** | while its object does | for the whole program, even with no objects |
| **Access** | `obj.member` | `Class::member` |

**Think of it as a global variable that lives in the class's scope** and follows its access rules.

### 6.2 Defining them

| Form | |
|---|---|
| **`static inline int s_x { 1 };`** | the modern way (C++17). Use this |
| `static constexpr int s_max { 10 };` | for constants. Already inline |
| `static int s_x;` in the class, and `int Foo::s_x { 1 };` in **one** `.cpp` | the older way |

⚠️ With the older way, forgetting the definition gives an "undefined reference". You don't write `static` again in the `.cpp`.

Static members can use `auto` and CTAD. Ordinary ones can't.

### 6.3 Static member functions

**They belong to the class and not to any object**, so:

- they're called with `Ticket::getNext()`
- **they have no `this`**, so they can't use ordinary members (which object's?) and can't be `const`
- they can use static members, including private ones

**Use one when a function needs private static data but no particular object.**

**All members static?** Then you probably want a namespace. A class like that is only worth it if you need private members.

**A word of care:** static data is still global state, with the drawbacks from [Chapter 7](../Chapter%207/Chapter%207%20-%20Scope,%20Duration,%20and%20Linkage%20-%20Study%20Guide.md). A private counter for IDs is a good use.

---

## 7. Friends (lessons 15.8, 15.9)

### 7.1 Friend functions

**A `friend` can access a class's private members without being one:**

```cpp
#include <iostream>

class Storage
{
public:
    Storage(int count, double weight) : m_count { count }, m_weight { weight } { }

    friend void print(const Storage& s);        // "this function may look inside"

private:
    int m_count {};
    double m_weight {};
};

void print(const Storage& s)                    // an ordinary function: no Storage::
{
    std::cout << s.m_count << ' ' << s.m_weight << '\n';
}

int main()
{
    Storage s { 5, 6.7 };
    print(s);
    return 0;
}
```

```text
5 6.7
```

- **The class grants friendship.** A function can't declare itself a friend.
- A friend isn't a member. It has no `this`, so you pass the object.
- The `friend` line can go anywhere in the class. Access specifiers don't affect it.
- One function can be a friend of two classes.
- A friend can be defined inside the class, and it's still a non-member.

### 7.2 Friend classes and friend member functions

```cpp
class Display;                   // forward declaration

class Sensor
{
    friend class Display;        // all of Display's functions may look inside

private:
    int m_reading {};
};
```

| Friendship is | Meaning |
|---|---|
| **not mutual** | `Display` can see into `Sensor`, not the reverse |
| **not transitive** | a friend of a friend isn't a friend |
| **not inherited** | (Chapter 24) |

You can also befriend just one member function: `friend void Display::show(const Sensor&);`. The compiler must have seen the full definition of `Display` before that line, so the order gets fiddly. With classes in their own headers, it mostly sorts itself out.

### 7.3 When to use them

**Rarely.** Every friend is one more piece of code that depends on the private details, and has to change when they do.

1. **First choice:** a non-member that uses the public functions.
2. **Second:** a member.
3. **Third:** a friend, when a function really does need inside access and can't sensibly be a member. The usual case is an operator such as `operator<<`, in Chapter 21.

**That's the design question in the Week 3 build:** `transfer` is neither a member nor a friend.

---

## 8. Ref Qualifiers (lesson 15.10, skim)

[Chapter 14 §5.2](../Chapter%2014/Chapter%2014%20-%20Introduction%20to%20Classes%20-%20Study%20Guide.md) warned about getters that return a reference, called on a temporary object. A **ref qualifier** lets you write one version for each case:

```cpp
#include <string>

class Employee
{
public:
    const std::string& getName() const &  { return m_name; }     // on a lasting object: a reference
    std::string        getName() const && { return m_name; }     // on a temporary: a copy

private:
    std::string m_name { "Joe" };
};
```

`&` matches lvalues and `&&` matches rvalues. If one overload has a qualifier, they all need one.

**Most code doesn't bother.** The usual approach is to return `const T&` and not keep references from temporaries. Recognize the syntax and move on.

---

## 9. Common Mistakes

| Mistake | Result | Fix |
|---|---|---|
| `void print() const` in the `.cpp`, without `Date::` | an unrelated function | `void Date::print() const` |
| `const` in only one of the two places | no matching declaration | same in both |
| Default argument repeated in the `.cpp` | error | only in the class |
| Function defined in a header, outside the class | multiple definition | `inline`, or a `.cpp` |
| `Date.cpp` not compiled | undefined reference | add it to the build |
| `static int s_x { 1 };` in the class | error | `static inline` |
| Using `m_x` in a static function | no object | make it non-static, or pass an object |
| Chaining functions that return by value | changes go to a copy | return `T&` |
| `Pair::isEqual` for a template | error | `Pair<T>::isEqual` |
| Template member functions in a `.cpp` | undefined reference | in the header |
| Writing an empty destructor | clutter | leave it out |
| `std::exit()` with cleanup pending | local destructors don't run | return from `main` |
| `friend` to get round a missing getter | tight coupling | improve the interface |

---

## 10. Key Takeaways

- **`this`** points to the object a member function was called on. Return `*this` by reference to allow chaining.
- **Class in the `.h`, longer functions in the `.cpp`** with `ClassName::`. Trivial ones stay in the class.
- Types that belong to a class can be **nested** in it.
- A **destructor** (`~Name()`) runs automatically at the end of an object's life, in reverse order of creation.
- Constructor gets the resource, destructor releases it: **RAII**.
- Template classes go entirely in headers. Outside the class, write `template <typename T>` and `Name<T>::`.
- **Static members** belong to the class: one copy, shared. Use `static inline`.
- **Static functions** have no `this`.
- **Friends** can see private members. Use them sparingly.

---

## 11. Glossary

| Term | Definition |
|---|---|
| **Destructor** | A member function that runs when an object is destroyed |
| **Forward declaration (class)** | `class Display;`: says a class exists |
| **Friend** | A function or class given access to private members |
| **Injected class name** | `Pair` meaning `Pair<T>` inside the template |
| **Member function chaining** | `a.f().g().h()` on one object |
| **Nested type** | A type defined in a class |
| **RAII** | Tying a resource to an object's lifetime |
| **Ref qualifier** | `&` or `&&` after a member function: which kind of object it accepts |
| **Static member function** | One that isn't called on an object |
| **Static member variable** | One variable shared by the whole class |
| **`this`** | A pointer to the current object |

---

## 12. Questions to Test Your Understanding

1. What does this print? What if `add` returned `Num` instead of `Num&`?

   ```cpp
   #include <iostream>

   class Num
   {
   public:
       Num& add(int x) { m_n += x; return *this; }
       int get() const { return m_n; }

   private:
       int m_n { 1 };
   };

   int main()
   {
       Num n {};
       n.add(2).add(3);
       std::cout << n.get() << '\n';
       return 0;
   }
   ```

   <details>
   <summary>Answer</summary>

   `6`. With `Num` by value, the first `add` changes `n` to 3 and returns a **copy**. The second changes that copy, which is thrown away. It would print `3`.

   </details>

2. What's the output?

   ```cpp
   #include <iostream>

   class T
   {
   public:
       explicit T(char c) : m_c { c } { std::cout << m_c; }
       ~T() { std::cout << '~' << m_c; }

   private:
       char m_c {};
   };

   int main()
   {
       T a { 'a' };
       {
           T b { 'b' };
       }
       T c { 'c' };
       return 0;
   }
   ```

   <details>
   <summary>Answer</summary>

   `ab~bc~c~a`. `b` is destroyed at the end of the inner block. At the end of `main`, `c` goes before `a`, in reverse order of creation.

   </details>

3. Fix this `.cpp` file. The class has `explicit Clock(int hour = 12);` and `int getHour() const;`.

   ```
   explicit Clock(int hour = 12) : m_hour { hour } { }
   int getHour() { return m_hour; }
   ```

   <details>
   <summary>Answer</summary>

   ```
   Clock::Clock(int hour) : m_hour { hour } { }
   int Clock::getHour() const { return m_hour; }
   ```

   Add `Clock::`, remove `explicit` and the default argument, repeat `const`.

   </details>

4. `m_` or `s_`, for an online store's `Order`? (a) the total price (b) how many orders have been made (c) the largest number of items allowed in any order (d) the customer's name

   <details>
   <summary>Answer</summary>

   (a) and (d): ordinary members, different for each order. (b): `static inline`. (c): `static constexpr`.

   </details>

5. Why can't a static member function be `const` or use `m_total`?

   <details>
   <summary>Answer</summary>

   It isn't called on an object, so it has no `this`. There's no object to promise not to change, and no way to tell whose `m_total` is meant. Pass an object in, or make it non-static.

   </details>

6. Each account needs a unique ID, given out in order. What do you need, and what happens to the IDs when an account is **copied**?

   <details>
   <summary>Answer</summary>

   A shared `static inline int` holding the next ID, and an ordinary member for each object's own. The constructor copies the shared value and increases it.

   The compiler's copy constructor copies **every member, including the ID**, and your constructor doesn't run. So two objects share one ID. Either delete the copy constructor, or write one that takes a new ID.

   </details>

7. `Helper` is a friend of `Vault`. Can `Vault` use `Helper`'s private members? Can a class that's a friend of `Helper` use `Vault`'s?

   <details>
   <summary>Answer</summary>

   No to both. Friendship isn't mutual, and isn't transitive.

   </details>

8. Does a class with a `std::string` and two `int` members need a destructor?

   <details>
   <summary>Answer</summary>

   No. When the object is destroyed, each member is destroyed too, and `std::string`'s own destructor frees its memory. You need one only if the class itself manages something, such as memory from `new`.

   </details>

9. Why do you write member functions of a normal class in a `.cpp`, but not those of a class template?

   <details>
   <summary>Answer</summary>

   A normal function is compiled once, and the linker connects the calls. A template is a pattern: the compiler generates `Pair<int>::isEqual` where it's used, so it needs the full definition **there**. In a `.cpp`, other files can't see it.

   </details>

10. `print(const Storage&)` was a friend. How would you avoid that, and what do you gain?

    <details>
    <summary>Answer</summary>

    Give `Storage` `const` getters for the count and weight, and have `print` use those. Then `print` doesn't depend on how the data is stored, so the private members can change without touching it. The cost: those values are now part of the public interface. If they shouldn't be, a member `print` is another option.

    </details>

---

## 13. Practice Ideas for Your Own Files

1. Split a class from Chapter 14 into `.h` and `.cpp`. Leave out `Date::` once, and the `.cpp` file once, and read both errors.
2. Add a printing destructor to a class. Create objects in `main`, in a block, in a function and as a `static` local. Predict the order first.
3. Write a class that counts how many of its objects are alive: up in the constructor, down in the destructor. Then copy one. The count goes wrong. Why?
4. The chapter quiz: a random `Monster` generator, with a nested enum, a namespace, and the `Random.h` from lesson 8.15. It brings together most of Chapters 13 to 15.
5. A `Triad<T>` class template with one member function defined outside the class.

---

## 14. Where This Goes Next

**For the Week 3 build on Saturday:**

| The build needs | From |
|---|---|
| `.h` and `.cpp` for one class | §2 |
| a unique ID for each account | §6 |
| constructor, `const` getters, `explicit` | [Chapter 14](../Chapter%2014/Chapter%2014%20-%20Introduction%20to%20Classes%20-%20Study%20Guide.md) |
| `enum class TransactionResult` | [Chapter 13 §5](../Chapter%2013/Chapter%2013%20-%20Enums%20and%20Structs%20-%20Study%20Guide.md) |
| `transfer(BankAccount&, BankAccount&, ...)` | [Chapter 12 §4](../Chapter%2012/Chapter%2012%20-%20References%20and%20Pointers%20-%20Study%20Guide.md) |

**It's done when all 17 checks print PASS.**

**After that:**

- **Chapter 16** (Week 4): `std::vector`, a class template with a destructor, like the ones here.
- **Chapter 19**: `new` and `delete`, when destructors become essential.
- **Chapter 21**: overloaded operators, where friends earn their place.
- **Chapter 22**: move semantics and smart pointers, which are RAII for memory.

---

*End of Chapter 15. The definition goes in the header and the work in the `.cpp`. Constructors set up, destructors clean up, and both run without being asked. What belongs to one object is a member, what belongs to all of them is `static`, and what only needs the public functions should be neither a member nor a friend. With that, you can build a complete class.*
