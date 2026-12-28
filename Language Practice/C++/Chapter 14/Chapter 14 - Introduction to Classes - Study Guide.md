# LearnCpp: Modern C++
## Chapter 14 — Introduction to Classes
**Source:** [learncpp.com, Chapter 14](https://www.learncpp.com/#Chapter14), lessons 14.1 to 14.17 and the chapter quiz
**In the plan:** lessons 14.1 to 14.8 on Wednesday, January 13, and 14.9 to the end on Thursday, January 14, Week 3 ([Learning Plan](../Learning%20Plan.md))

---

**A struct holds data and hopes everyone treats it properly. A class holds data and makes sure of it.**

```cpp
struct Fraction { int numerator { 0 }; int denominator { 1 }; };

void oops(Fraction& f)
{
    f.denominator = 0;          // nothing stops this
}
```

"The denominator isn't 0" is a **class invariant**: something that must be true for the object to make sense. The whole chapter is about enforcing invariants, and it takes two tools:

1. **Private data** (§4), so that outside code can't break the rule.
2. **Constructors** (§7), so that the object starts out obeying it.

**That's also the answer to the Week 3 checkpoint, *why does a constructor exist?*** Once the data is private, nobody outside can set the starting values. The constructor does, and it's guaranteed to run.

| § | Topic | Lessons |
|---|---|---|
| **§1–§3** | OOP, classes, member functions, `const` member functions | 14.1–14.4 |
| **§4–§6** | **Public and private**, getters and setters, encapsulation | 14.5–14.8 |
| **§7–§9** | **Constructors** | 14.9–14.12 |
| **§10–§12** | Temporaries, **copying**, copy elision | 14.13–14.15 |
| **§13–§14** | `explicit`, `constexpr` classes | 14.16–14.17 |

**It's the longest chapter so far.** §3, §4 and §8 are the ones to know without looking.

**About this guide.** Written in its own words with its own examples. Programs were compiled with g++ 13.2 (`-std=c++20 -Wall -Wextra`), and the outputs shown are real. Points beyond the lessons are marked *(context)*. The examples avoid giving away the [Week 3 bank account](../Weekly%20Practice%20Builds/week3_bank_account/bank_account.h).

---

## 1. Objects and Classes (lessons 14.1, 14.2)

### 1.1 Two styles

| Procedural | Object-oriented |
|---|---|
| data here, functions there | data and the functions that use it, together |
| `eat(you, apple)` | `you.eat(apple)` |

**Object-oriented programming (OOP)** builds programs from objects that have both properties and behavior. The words you'll hear with it, inheritance, encapsulation, abstraction and polymorphism, mostly come later.

### 1.2 Class or struct?

```cpp
class Date                       // the same as a struct, with one difference
{
public:
    int year {};
};
```

**Technically, one thing differs: members are `private` by default in a class, and `public` in a struct.** By convention:

| Use a `struct` | Use a `class` |
|---|---|
| plain data, where any values are fine | there's an invariant to protect |
| no constructors, no private members | private data, public functions |

You've used classes all along: `std::string` and `std::string_view`.

---

## 2. Member Functions (lesson 14.3)

```cpp
#include <iostream>

struct Date
{
    int year {};
    int month {};
    int day {};

    void print() const                             // a member function
    {
        std::cout << year << '/' << month << '/' << day << '\n';
    }
};

int main()
{
    Date today { 2027, 1, 13 };
    Date exam { 2027, 5, 4 };
    today.print();                                 // works on today
    exam.print();                                  // works on exam
    return 0;
}
```

```text
2027/1/13
2027/5/4
```

- The object before the dot is the **implicit object**. Inside the function, `year` means *that object's* `year`.
- Members can be **used before they're declared**, within the class. So functions can go first, data last.
- ⚠️ But data members are **initialized in the order they're declared**. Don't let one depend on a later one.
- Member functions can be **overloaded** like any other.
- Functions defined inside the class are **implicitly inline**, so they can go in headers.

**Structs can have member functions too.** Just avoid giving them constructors, or they're no longer aggregates. For functions with no data at all, use a namespace.

---

## 3. `const` Member Functions (lesson 14.4)

**A `const` object can only have `const` member functions called on it:**

```cpp
#include <iostream>

class Counter
{
public:
    void increment()       { ++m_count; }          // changes the object
    int getCount() const   { return m_count; }     // promises not to

private:
    int m_count { 0 };
};

void show(const Counter& c)            // const reference
{
    std::cout << c.getCount() << '\n';
    // c.increment();                  // error: c is const here
}

int main()
{
    Counter c {};
    c.increment();
    c.increment();
    show(c);
    return 0;
}
```

```text
2
```

- `const` goes **after the parameter list**: `int getCount() const`.
- Inside such a function, changing a member is a compile error.
- `const` functions can be called on every object. Non-const ones only on non-const objects.

**Rule: if a member function doesn't change the object, make it `const`.**

⚠️ **This isn't optional in practice.** You pass objects by `const&` (Chapter 12), so without `const` your getters can't be used there. The error looks like this, and means "a non-const function was called on a const object":

```
error: passing 'const Counter' as 'this' argument discards qualifiers
```

**Constructors can't be `const`.** They have to set up the object, even a `const` one.

---

## 4. Public and Private (lesson 14.5)

| Access level | Who can use the member |
|---|---|
| **`public`** | anyone |
| **`private`** | only members of the same class |
| `protected` | also derived classes (Chapter 24) |

```cpp
#include <iostream>

class Point
{
public:                                 // everything below is public...
    void set(int x, int y)
    {
        m_x = x;
        m_y = y;
    }
    void print() const
    {
        std::cout << '(' << m_x << ", " << m_y << ")\n";
    }
    bool isEqual(const Point& other) const
    {
        return m_x == other.m_x && m_y == other.m_y;   // other's private members: allowed
    }

private:                                // ...until this
    int m_x {};
    int m_y {};
};

int main()
{
    Point a {};
    Point b {};
    a.set(3, 4);
    // a.m_x = 7;                       // error: m_x is private
    a.print();
    std::cout << std::boolalpha << a.isEqual(b) << '\n';
    return 0;
}
```

```text
(3, 4)
false
```

- **Convention: data private, functions public.** For structs, don't use access specifiers.
- **Name private data with `m_`.** You can tell at a glance what belongs to the object, and `x` stays free for parameters.
- ⚠️ **Access is per class, not per object.** A `Point` can read *another* `Point`'s private members, as `isEqual` does.
- A class with private data isn't an aggregate, so `Point { 3, 4 }` needs a constructor (§7).

---

## 5. Getters and Setters (lessons 14.6, 14.7)

### 5.1 Access functions

```cpp
class Thermostat
{
public:
    int getTarget() const { return m_target; }     // getter: const

    void setTarget(int degrees)                    // setter: can refuse bad values
    {
        if (degrees >= 5 && degrees <= 30)
            m_target = degrees;
    }

private:
    int m_target { 20 };
};
```

**Common naming:** `getTarget`/`setTarget`, or `target()`/`setTarget()`.

**Don't write one for every member by habit.** A class that has a getter and setter for everything might as well be a struct. **Offer actions, not raw access:** `deposit(amount)`, not `setBalance(x)`.

### 5.2 Returning a member by reference

For a class-type member, returning by value makes a copy each time. **Return a `const` reference**:

```cpp
#include <iostream>
#include <string>
#include <string_view>

class Player
{
public:
    void setName(std::string_view name) { m_name = name; }
    const std::string& getName() const { return m_name; }      // no copy

private:
    std::string m_name {};
};

int main()
{
    Player p {};
    p.setName("Mina");
    std::cout << p.getName() << '\n';
    return 0;
}
```

```text
Mina
```

It's safe, because the member lives as long as the object, and the caller has the object.

⚠️ **Except with a temporary object.** `const std::string& n { makePlayer().getName() };` dangles as soon as the line is over. Use the result in the same expression, or copy it into a `std::string`.

⚠️ **Never return a non-const reference to private data.** `std::string& getName()` would let anyone write `p.getName() = "";`, so the member might as well be public.

---

## 6. Why Hide Data? (lesson 14.8)

- The **interface** is the public part: what users of the class work with.
- The **implementation** is everything else: how it works.

**Encapsulation** (or *data hiding*) keeps them apart. Four benefits:

| Benefit | Why |
|---|---|
| **Easier to use** | you can use `std::string` without knowing how it stores text |
| **Protects invariants** | only member functions can change the data |
| **Easier to debug** | if a value is wrong, few functions could have done it |
| **Easier to change** | you can rework the inside without breaking the callers |

**Prefer non-member functions** when they can do the job through the public interface. The class stays small, and there's less code able to break the invariant. A `print` that only uses getters doesn't need to be a member.

**A rough guide:**

| Make it | When |
|---|---|
| **a member** | the language requires it (constructors), or it needs private data |
| **a non-member** | it can be done with the public functions |

**Your Week 3 build asks why `transfer` needs to be neither a member nor a friend.** Look at what it has to do, and which of the public functions already do that.

**Order inside a class: public first, private last.** Readers want the interface.

---

## 7. Constructors (lesson 14.9)

**A constructor is a function that runs automatically when an object is created:**

```cpp
#include <iostream>

class Point
{
public:
    Point(int x, int y)                 // same name as the class, no return type
        : m_x { x }
        , m_y { y }
    {
        std::cout << "Point(" << m_x << ", " << m_y << ") made\n";
    }

private:
    int m_x {};
    int m_y {};
};

int main()
{
    Point p { 3, 4 };
    // Point q { 3 };                   // error: no matching constructor
    return 0;
}
```

```text
Point(3, 4) made
```

- **Same name as the class, no return type**, not even `void`.
- Arguments are matched to a constructor by overload resolution. If none matches, it's a compile error.
- Arguments may be converted: a `Point` made with `'a'` for `x` would get 97.
- Constructors don't *create* the object. The compiler has already reserved the memory. They **initialize** it.

---

## 8. Member Initializer Lists (lesson 14.10)

### 8.1 Initialize, don't assign

**The part after the colon sets the members' starting values.** The body runs afterwards:

```cpp
class A
{
public:
    A(int x) : m_x { x } { }          // initializes: do this

private:
    int m_x {};
};

class B
{
public:
    B(int x) { m_x = x; }             // initializes to 0, then assigns: avoid

private:
    int m_x {};
};
```

**Why it matters:** `const` members and references **can't** be assigned, only initialized. For class-type members, initializing also avoids doing the work twice.

### 8.2 Order

⚠️ **Members are initialized in the order they're declared in the class, not the order in the list:**

```cpp
// warns: m_y is used before it's initialized
class Bad
{
public:
    Bad(int x, int y)
        : m_y { y }
        , m_x { m_y + x }          // runs FIRST, because m_x is declared first
    {
    }

private:
    int m_x {};
    int m_y {};
};
```

**Write the list in declaration order**, and don't initialize one member from another. `-Wall` warns about both (`-Wreorder`, `-Wuninitialized`).

### 8.3 Which value does a member get?

1. The member initializer list, if it's mentioned there
2. Otherwise, its default member initializer (`int m_x { 5 };`)
3. ⚠️ Otherwise, for an `int` and the like: **garbage**

**Give every member a default initializer** and case 3 never happens.

### 8.4 When the arguments are bad

The constructor is where the invariant begins, so it has to deal with bad input. The options:

- use a safe value instead
- `assert`, if it could only be a bug
- throw an exception (Chapter 27), usually the best choice
- have a separate function check first and return `std::optional`

---

## 9. Default and Delegating Constructors (lessons 14.11, 14.12)

### 9.1 The default constructor

**One that can be called with no arguments.** `Point p {};` uses it.

⚠️ **The compiler makes one for you only if you've written no constructors at all.** Add any constructor and `Point p {};` stops working. To get it back:

```cpp
class Point
{
public:
    Point() = default;                               // "generate the usual one"
    Point(int x, int y) : m_x { x }, m_y { y } { }

private:
    int m_x {};
    int m_y {};
};
```

- **Prefer `= default`** to an empty body `Point() { }`.
- **Only provide one if it makes sense.** `Fraction {}` can be 0/1. An `Employee` with no name can't be anything.
- ⚠️ `Point p();` declares a **function**. Use `Point p {};`.

### 9.2 Default arguments

Often one constructor can do several jobs:

```cpp
#include <iostream>

class Fraction
{
public:
    Fraction(int numerator = 0, int denominator = 1)
        : m_numerator { numerator }
        , m_denominator { denominator }
    {
        if (m_denominator == 0)               // protect the invariant
            m_denominator = 1;
    }

    void print() const
    {
        std::cout << m_numerator << '/' << m_denominator << '\n';
    }

private:
    int m_numerator {};
    int m_denominator { 1 };                  // invariant: never 0
};

int main()
{
    Fraction a {};
    Fraction b { 3 };
    Fraction c { 3, 4 };
    Fraction d { 3, 0 };
    a.print();
    b.print();
    c.print();
    d.print();
    return 0;
}
```

```text
0/1
3/1
3/4
3/1
```

It's also the default constructor, since all its arguments are optional. (Having both this and `Fraction() = default;` would be ambiguous.)

*(Silently turning 3/0 into 3/1 keeps the example short. In real code an exception would be more honest.)*

**Put the required parameters first**, then the ones with defaults.

### 9.3 Delegating

When constructors share work, one can hand over to another **in its initializer list**:

```cpp
#include <iostream>
#include <string>
#include <string_view>

class Employee
{
public:
    Employee(std::string_view name)
        : Employee { name, 0 }                      // delegates
    {
    }

    Employee(std::string_view name, int id)
        : m_name { name }
        , m_id { id }
    {
        std::cout << m_name << ' ' << m_id << '\n';
    }

private:
    std::string m_name {};
    int m_id {};
};

int main()
{
    Employee a { "James" };
    Employee b { "Dave", 42 };
    return 0;
}
```

```text
James 0
Dave 42
```

- A constructor that delegates can't initialize members as well.
- ⚠️ **Calling a constructor in the body doesn't work.** `Employee(name, 0);` in there makes a separate temporary and throws it away.

---

## 10. Temporary Objects (lesson 14.13)

**An object with no name, which lasts until the end of the full expression:**

```cpp
#include <iostream>

class IntPair
{
public:
    IntPair(int x, int y) : m_x { x }, m_y { y } { }
    int x() const { return m_x; }
    int y() const { return m_y; }

private:
    int m_x {};
    int m_y {};
};

void print(const IntPair& p)
{
    std::cout << p.x() << ' ' << p.y() << '\n';
}

IntPair swapped(const IntPair& p)
{
    return IntPair { p.y(), p.x() };       // a temporary, returned
}

int main()
{
    print(IntPair { 1, 2 });               // type written
    print({ 3, 4 });                       // type worked out from the parameter
    print(swapped({ 5, 6 }));
    return 0;
}
```

```text
1 2
3 4
6 5
```

- Temporaries are **rvalues**, so they bind to `const T&` or a value parameter, not to `T&`.
- **To convert:** `static_cast<int>(x)` for fundamental types, and `std::string { sv }` for class types.

---

## 11. The Copy Constructor (lesson 14.14)

**It initializes a new object from an existing one of the same type.** The compiler writes one for you that copies each member:

```cpp
#include <iostream>

class Fraction
{
public:
    Fraction(int n, int d) : m_n { n }, m_d { d } { }

    Fraction(const Fraction& other)            // written out only to show when it runs
        : m_n { other.m_n }
        , m_d { other.m_d }
    {
        std::cout << "copied\n";
    }

    void print() const { std::cout << m_n << '/' << m_d << '\n'; }

private:
    int m_n {};
    int m_d { 1 };
};

void printByValue(Fraction f)            { f.print(); }
void printByReference(const Fraction& f) { f.print(); }

int main()
{
    Fraction a { 5, 3 };
    Fraction b { a };                 // copy
    printByValue(b);                  // another copy
    printByReference(b);              // none
    return 0;
}
```

```text
copied
copied
5/3
5/3
```

**The rules:**

- **Don't write one unless you need to.** The compiler's is right for ordinary classes.
- The parameter must be a reference, and should be `const T&`. By value, calling it would need a copy, which would need a copy...
- A copy constructor should do nothing except copy.
- `= default` asks for the usual one explicitly. **`= delete` forbids copying:**

```cpp
// does not compile: use of deleted function
class Ticket
{
public:
    Ticket(int number) : m_number { number } { }
    Ticket(const Ticket&) = delete;

private:
    int m_number {};
};

int main()
{
    Ticket a { 7 };
    Ticket b { a };
}
```

**That's the Week 3 stretch goal:** two accounts with the same ID make no sense, so copying one shouldn't compile.

*(To forbid `b = a` as well, delete the copy **assignment** operator too: `Ticket& operator=(const Ticket&) = delete;`. That's in Chapter 21. The **rule of three**: a class that needs its own copy constructor, copy assignment or destructor probably needs all three.)*

---

## 12. Initialization and Copy Elision (lesson 14.15)

**All the forms from Chapter 1 work for classes:**

| Form | Calls |
|---|---|
| `Foo f {};` | default constructor |
| `Foo f { 5 };` or `Foo f(5);` | `Foo(int)` |
| `Foo f = 5;` | `Foo(int)`, only if it isn't `explicit` (§13) |
| `Foo f { other };` | copy constructor |

**Copy elision:** the compiler can leave out copies that aren't needed, even if the copy constructor prints something. `Foo f { Foo { 5 } };` makes **one** object, and since C++17 that's guaranteed.

**In practice:** return objects by value without worrying. **And never rely on a copy constructor's side effects**, because the copy may not happen.

---

## 13. Converting Constructors and `explicit` (lesson 14.16)

**A constructor that takes one argument is also a conversion**, unless you say otherwise:

```cpp
#include <iostream>

class Dollars
{
public:
    Dollars(int amount) : m_amount { amount } { }
    int get() const { return m_amount; }

private:
    int m_amount {};
};

void print(const Dollars& d) { std::cout << '$' << d.get() << '\n'; }

int main()
{
    print(5);            // int quietly becomes Dollars. Did the caller mean that?
    return 0;
}
```

```text
$5
```

**`explicit` turns that off:**

```cpp
// does not compile: Dollars(int) is explicit
class Dollars
{
public:
    explicit Dollars(int amount) : m_amount { amount } { }

private:
    int m_amount {};
};

void print(const Dollars&) { }

int main()
{
    print(Dollars { 5 });     // fine: it's written out
    print(5);                 // error
}
```

| Still works with `explicit` | Doesn't |
|---|---|
| `Dollars d { 5 };`, `Dollars d(5);` | `Dollars d = 5;` |
| `print(Dollars { 5 });` | `print(5);` |
| `static_cast<Dollars>(5)` | `return 5;` or `return { 5 };` from a function that returns `Dollars` |

⚠️ **Only one user-defined conversion can happen automatically.** A function that wants an `Employee(std::string_view)` can't take `"Joe"`, because that needs text → view → `Employee`. Pass `Employee { "Joe" }`.

**Best practice: make constructors that can be called with one argument `explicit`.** That includes ones where the other arguments have defaults, which is why it's on `BankAccount(std::string_view owner, long long startingCents = 0)`. Copy constructors shouldn't be `explicit`.

---

## 14. `constexpr` Classes (lesson 14.17)

Make the constructor and the member functions `constexpr`, and objects can be used at compile-time:

```cpp
#include <iostream>

class Pair
{
public:
    constexpr Pair(int x, int y) : m_x { x }, m_y { y } { }
    constexpr int larger() const { return m_x > m_y ? m_x : m_y; }

private:
    int m_x {};
    int m_y {};
};

int main()
{
    constexpr Pair p { 5, 6 };
    static_assert(p.larger() == 6);        // checked while compiling
    std::cout << p.larger() << '\n';
    return 0;
}
```

```text
6
```

- As with functions, they still work at runtime.
- `constexpr` on a member function doesn't make it `const`. Write both.
- Aggregates need nothing special, except `constexpr` on their member functions.

A nice extra for small value types. It isn't needed for the Week 3 build.

---

## 15. Common Mistakes

| Mistake | Result | Fix |
|---|---|---|
| Missing `const` on a getter | "discards qualifiers" on a const object | `int get() const` |
| Forgetting `public:` in a class | everything's private | add it |
| Assigning in the constructor body | fails for `const` and reference members | initializer list |
| List in a different order from the declarations | possibly uninitialized values | match the order |
| `Point p();` | declares a function | `Point p {};` |
| Adding a constructor, then using `Point p {};` | no default constructor | `Point() = default;` |
| Constructor called from another's body | a temporary is made and dropped | delegate in the list |
| Returning `T&` to private data | anyone can change it | `const T&` |
| Keeping a reference from a temporary's getter | dangling | copy it |
| One-argument constructor without `explicit` | surprise conversions | `explicit` |
| Setters for everything | no invariant is protected | offer actions |
| `m_x { m_x }`, or a parameter with the member's name | initializes from itself | use `m_` |
| Missing `;` after the class | an odd error further down | add it |

---

## 16. Key Takeaways

- A **class** bundles data with the functions that look after it. Its job is to keep an **invariant** true.
- `class` is private by default and `struct` is public. Otherwise they're the same.
- **Data private, functions public.** Name private data `m_`.
- Member functions that change nothing are **`const`**.
- Getters for class types return **`const T&`**.
- Prefer non-member functions when the public interface is enough.
- A **constructor** guarantees a valid start. Use the **member initializer list**, in declaration order.
- Writing any constructor removes the automatic default one.
- The compiler writes a copy constructor. `= delete` forbids copying.
- **`explicit`** on constructors that can take one argument.
- Return objects by value. The compiler removes the copies.

---

## 17. Glossary

| Term | Definition |
|---|---|
| **Access function** | A getter or setter |
| **Access specifier** | `public:`, `private:` or `protected:` |
| **Class** | A type that bundles data and functions, private by default |
| **Class invariant** | A condition that must hold for an object to be valid |
| **`const` member function** | One that promises not to change the object |
| **Constructor** | A member function that initializes a new object |
| **Converting constructor** | One that can be used for implicit conversion |
| **Copy constructor** | Initializes an object from another of the same type |
| **Copy elision** | Leaving out unnecessary copies |
| **Default constructor** | One that needs no arguments |
| **Delegating constructor** | One that calls another constructor of the same class |
| **Encapsulation** | Hiding the implementation behind a public interface |
| **`explicit`** | Stops a constructor being used for implicit conversion |
| **Implicit object** | The object a member function was called on |
| **Interface / implementation** | What users see / how it works |
| **Member function** | A function that belongs to a class |
| **Member initializer list** | The `: m_x { x }` part of a constructor |
| **OOP** | Object-oriented programming |
| **Temporary object** | An unnamed object that lasts for one expression |

---

## 18. Questions to Test Your Understanding

1. Why have constructors at all? Why not make the object and then call `setValues()`?

   <details>
   <summary>Answer</summary>

   Someone would forget to call it, and between creation and the call the object would be invalid. A constructor runs **automatically and can't be skipped**, so every object starts out valid. It's also the only way to initialize `const` and reference members, and lets you create `const` objects.

   </details>

2. Find the three errors.

   ```
   class Box
   {
       int m_width {};
       Box(int width) { m_width = width; }
       int getWidth() { return m_width; }
   };

   int main()
   {
       const Box b { 5 };
       std::cout << b.getWidth();
   }
   ```

   <details>
   <summary>Answer</summary>

   - There's no `public:`, so the constructor is private.
   - `getWidth` is private for the same reason.
   - `getWidth` isn't `const`, so it can't be called on a `const Box`.

   Also not good style: assigning in the body, where it should use `: m_width { width }`, and no `explicit`.

   </details>

3. Struct or class? (a) an RGB color, each part any `unsigned char` (b) a time of day, minutes 0 to 59 (c) a bank account (d) the three results a function returns

   <details>
   <summary>Answer</summary>

   (a) **struct**: every combination is valid. (b) **class**: there's a range to protect. (c) **class**. (d) **struct**.

   </details>

4. What does this print?

   ```cpp
   #include <iostream>

   class Thing
   {
   public:
       Thing() { std::cout << 'D'; }
       Thing(int) { std::cout << 'I'; }
       Thing(const Thing&) { std::cout << 'C'; }
   };

   void byValue(Thing) { }
   void byRef(const Thing&) { }

   int main()
   {
       Thing a {};
       Thing b { 5 };
       Thing c { b };
       byValue(a);
       byRef(a);
       byRef(7);
       std::cout << '\n';
       return 0;
   }
   ```

   <details>
   <summary>Answer</summary>

   `DICCI`. `a`: D. `b`: I. `c`: C. `byValue(a)`: C. `byRef(a)`: nothing. `byRef(7)`: I, because 7 is converted to a temporary `Thing`. With `explicit Thing(int)`, that last call wouldn't compile.

   </details>

5. What are the members' values after `Foo f { 1 };`?

   ```cpp
   class Foo
   {
   public:
       Foo(int a) : m_a { a } { }

   private:
       int m_a { 7 };
       int m_b { 8 };
       int m_c;
   };
   ```

   <details>
   <summary>Answer</summary>

   `m_a` is 1: the list wins over the default. `m_b` is 8, its default. `m_c` is **uninitialized**, so reading it is undefined behavior.

   </details>

6. Should each be a member or not? For a `Circle` with a private radius and `getRadius()`: (a) the constructor (b) `setRadius` that refuses negative values (c) `area` (d) `print`, in the format your program wants

   <details>
   <summary>Answer</summary>

   (a) and (b) **members**: the first must be, and the second writes private data. (c) can be either: it works through `getRadius()`, though many would make it a member, since it's a basic property of a circle. (d) **non-member**: it only needs the public interface, and the format belongs to your program.

   </details>

7. `Counter(const Counter c)` is rejected as a copy constructor. Why?

   <details>
   <summary>Answer</summary>

   Passing `c` by value means copying the argument, which calls the copy constructor, which needs its argument copied, and so on forever. The parameter must be a reference: `const Counter& c`.

   </details>

8. How can `isEqual(const Point& other) const` read `other.m_x`, if `m_x` is private?

   <details>
   <summary>Answer</summary>

   Access control is **per class**. Code in a member function of `Point` can use the private members of any `Point`, not only of the implicit object.

   </details>

9. Which compile, given `explicit Meters(double value);`? (a) `Meters m { 2.0 };` (b) `Meters m = 2.0;` (c) `walk(3.0);`, where `walk` takes a `Meters` (d) `walk(Meters { 3.0 });`

   <details>
   <summary>Answer</summary>

   (a) and (d). The others need an implicit conversion from `double` to `Meters`, which `explicit` forbids.

   </details>

10. A classmate writes `class Account` with `getBalance()` and `setBalance(int)`, and nothing else. What have they gained over a struct?

    <details>
    <summary>Answer</summary>

    Very little. Anyone can still set any balance, so no invariant is protected. Two gains are possible: `setBalance` could check the value later, and there's one place for a breakpoint. Better to have functions for what an account really does, `deposit` and `withdraw`, each of which keeps the balance valid.

    </details>

11. Why might the order `Employee(int id = 0, std::string_view name)` not compile, and how would you arrange it?

    <details>
    <summary>Answer</summary>

    Default arguments must be on the right. Put the required parameter first: `Employee(std::string_view name, int id = 0)`. It can then be called with one argument, so mark it `explicit`.

    </details>

---

## 19. Practice Ideas for Your Own Files

1. The lesson 14.5 quiz: a `Point3d` class with `setValues`, `print` and `isEqual`. Then replace `setValues` with a constructor.
2. Turn your `Fraction` struct from Chapter 13 into a class that can never hold a zero denominator. Try to break it from `main`.
3. The chapter quiz: `Point2d` with `distanceTo`. Make the constructor `explicit` if it can take one argument.
4. Add a copy constructor that prints a message to one of your classes, and count the copies as you pass it around. Then change the parameters to `const&`.
5. Remove `const` from a getter, use the object through a `const&`, and learn to recognize the error.

---

## 20. Where This Goes Next

- **[Chapter 9](../Chapter%209/Chapter%209%20-%20Error%20Detection%20and%20Handling%20-%20Study%20Guide.md)**: invariants and `assert`.
- **[Chapter 12](../Chapter%2012/Chapter%2012%20-%20References%20and%20Pointers%20-%20Study%20Guide.md)**: `const&`, in nearly every member function here.
- **[Chapter 13](../Chapter%2013/Chapter%2013%20-%20Enums%20and%20Structs%20-%20Study%20Guide.md)**: structs, for when there's nothing to protect.
- **[Chapter 15](../Chapter%2015/Chapter%2015%20-%20More%20on%20Classes%20-%20Study%20Guide.md)**: next. Classes in `.h` and `.cpp` files, `static` members, and destructors, the opposite of constructors.
- **[Week 3 build](../Weekly%20Practice%20Builds/week3_bank_account/main.cpp)**: Saturday. Private balance, `const` getters, a checked constructor, and `explicit`.
- **Chapter 21**: `==`, `+` and `<<` for your own classes.

---

*End of Chapter 14. A class is a promise about its data. Private members keep others from breaking it, the constructor makes it true from the first moment, and every member function leaves it true when it returns. Mark what doesn't change as `const`, mark one-argument constructors `explicit`, and before you write any class, finish this sentence: "it must always be true that..."*
