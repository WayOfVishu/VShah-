# C++ Learning Plan: Dec 28 to Jan 31

Five weeks through [LearnCpp](https://www.learncpp.com/), at about 3-4 hours
per weekday. New material Monday to Friday, a build on Saturday, a light
review on Sunday.

<<<<<<< HEAD
The builds are starter projects in the `Weekly Practice Builds` folder. Keep this file
next to that folder so the links work. Setup help is in
[Weekly Practice Builds/README.md](Weekly%20Practice%20Builds/README.md).

Chapter links below (1 to 15) open the study guide for that chapter.
=======
The builds are starter projects in the `cpp-builds` folder. Keep this file next
to that folder so the links work. Setup help is in
[cpp-builds/README.md](cpp-builds/README.md).
>>>>>>> 772295c76a18aebb34852b6c84fee4eb5239c1bd

## At a glance

| Week | Chapters | Weekend build |
|---|---|---|
<<<<<<< HEAD
| 1: Dec 28-Jan 3 | 0-6 | [Unit converter](Weekly%20Practice%20Builds/week1_unit_converter/) |
| 2: Jan 4-10 | 7-11, F.1, 12.1-12.6 | [Guessing game](Weekly%20Practice%20Builds/week2_guessing_game/) |
| 3: Jan 11-17 | 12.7-15 | [Bank account](Weekly%20Practice%20Builds/week3_bank_account/) |
| 4: Jan 18-24 | 16-21 | [Tic-tac-toe](Weekly%20Practice%20Builds/week4a_tic_tac_toe/) and [mini vector](Weekly%20Practice%20Builds/week4b_mini_vector/) |
| 5: Jan 25-31 | 22-28 | [Expense tracker](Weekly%20Practice%20Builds/week5_expense_tracker/) (capstone) |
=======
| 1: Dec 28-Jan 3 | 0-6 | [Unit converter](cpp-builds/week1_unit_converter/) |
| 2: Jan 4-10 | 7-11, F.1, 12.1-12.6 | [Guessing game](cpp-builds/week2_guessing_game/) |
| 3: Jan 11-17 | 12.7-15 | [Bank account](cpp-builds/week3_bank_account/) |
| 4: Jan 18-24 | 16-21 | [Tic-tac-toe](cpp-builds/week4a_tic_tac_toe/) and [mini vector](cpp-builds/week4b_mini_vector/) |
| 5: Jan 25-31 | 22-28 | [Expense tracker](cpp-builds/week5_expense_tracker/) (capstone) |
>>>>>>> 772295c76a18aebb34852b6c84fee4eb5239c1bd

**Skim:** 0.1-0.4, 5.4, 7.14, 8.7, 15.10, 16.12, 17.5, 19.4-19.5, 20.5, 25.8,
26.5-26.6, 27.7, 27.10, 28.7.
**Skip for now:** Chapter O, F.2-F.4, the appendices.

## Routine

**Each weekday**
1. Rewrite something from yesterday from memory (15 min).
2. Read the lessons, typing and changing the examples as you go.
3. Take the chapter quiz without notes. If you miss more than about a quarter,
   reread those lessons only.
4. Write a small program of your own using the day's idea (30 min or more).

**Each Saturday**
1. Open that week's folder and read the `.h` files first.
2. Do one `TODO`, compile, run, repeat.
3. When it works, try a stretch goal from the top of `main.cpp`.

**Each Sunday, about an hour**
- Redo the quiz questions you missed that week.
- Read through your mistakes log (each confusing error, its cause, its fix).
- Explain the week's hardest idea out loud, as if teaching it.
- Finish the build or catch up if you need to, then rest.

## Before Monday, Dec 28

- [ ] Install an IDE and compile a test program (lessons 0.6-0.7)
- [ ] Unzip `cpp-builds.zip` next to this file

---

## Week 1: Basics (Dec 28-Jan 3)

<<<<<<< HEAD
- [ ] Mon Dec 28: chapter 0 and [chapter 1](Chapter%201/Chapter%201%20-%20C++%20Basics%20-%20Study%20Guide.md)
- [ ] Tue Dec 29: [chapter 2](Chapter%202/Chapter%202%20-%20Functions%20and%20Files%20-%20Study%20Guide.md)
- [ ] Wed Dec 30: [chapter 3](Chapter%203/Chapter%203%20-%20Debugging%20C++%20Programs%20-%20Study%20Guide.md)
- [ ] Thu Dec 31: [chapter 4](Chapter%204/Chapter%204%20-%20Fundamental%20Data%20Types%20-%20Study%20Guide.md)
- [ ] Fri Jan 1: [chapter 5](Chapter%205/Chapter%205%20-%20Constants%20and%20Strings%20-%20Study%20Guide.md) and [chapter 6](Chapter%206/Chapter%206%20-%20Operators%20-%20Study%20Guide.md)
- [ ] **Sat Jan 2, build:** [`week1_unit_converter`](Weekly%20Practice%20Builds/week1_unit_converter/)
=======
- [ ] Mon Dec 28: chapters 0-1
- [ ] Tue Dec 29: chapter 2
- [ ] Wed Dec 30: chapter 3
- [ ] Thu Dec 31: chapter 4
- [ ] Fri Jan 1: chapters 5-6
- [ ] **Sat Jan 2, build:** [`week1_unit_converter`](cpp-builds/week1_unit_converter/)
>>>>>>> 772295c76a18aebb34852b6c84fee4eb5239c1bd
- [ ] Sun Jan 3: review

**Build practises:** functions, header files, `constexpr`, `if`, the debugger.
**Done when:** all four conversions match the examples in the headers, and an
invalid menu choice gets a message.

**Before moving on:** can you write a multi-file program and find a bug with
the debugger?

## Week 2: Control flow and functions (Jan 4-10)

<<<<<<< HEAD
- [ ] Mon Jan 4: [chapter 7](Chapter%207/Chapter%207%20-%20Scope,%20Duration,%20and%20Linkage%20-%20Study%20Guide.md)
- [ ] Tue Jan 5: [chapter 8](Chapter%208/Chapter%208%20-%20Control%20Flow%20-%20Study%20Guide.md)
- [ ] Wed Jan 6: [chapter 9](Chapter%209/Chapter%209%20-%20Error%20Detection%20and%20Handling%20-%20Study%20Guide.md) and [chapter 10](Chapter%2010/Chapter%2010%20-%20Type%20Conversion,%20Aliases,%20and%20Deduction%20-%20Study%20Guide.md)
- [ ] Thu Jan 7: [chapter 11 and F.1](Chapter%2011/Chapter%2011%20-%20Function%20Overloading%20and%20Function%20Templates%20-%20Study%20Guide.md)
- [ ] Fri Jan 8: [lessons 12.1-12.6](Chapter%2012/Chapter%2012%20-%20References%20and%20Pointers%20-%20Study%20Guide.md)
- [ ] **Sat Jan 9, build:** [`week2_guessing_game`](Weekly%20Practice%20Builds/week2_guessing_game/)
=======
- [ ] Mon Jan 4: chapter 7
- [ ] Tue Jan 5: chapter 8
- [ ] Wed Jan 6: chapters 9-10
- [ ] Thu Jan 7: chapter 11 and F.1
- [ ] Fri Jan 8: lessons 12.1-12.6
- [ ] **Sat Jan 9, build:** [`week2_guessing_game`](cpp-builds/week2_guessing_game/)
>>>>>>> 772295c76a18aebb34852b6c84fee4eb5239c1bd
- [ ] Sun Jan 10: review

**Build practises:** loops, input validation, templates, references.
**Done when:** you can play several rounds in a row, and none of the bad inputs
listed in `main.cpp` break it.

## Week 3: Pointers and classes (Jan 11-17)

<<<<<<< HEAD
- [ ] Mon Jan 11: [12.7 to the end of chapter 12](Chapter%2012/Chapter%2012%20-%20References%20and%20Pointers%20-%20Study%20Guide.md)
- [ ] Tue Jan 12: [chapter 13](Chapter%2013/Chapter%2013%20-%20Enums%20and%20Structs%20-%20Study%20Guide.md)
- [ ] Wed Jan 13: [lessons 14.1-14.8](Chapter%2014/Chapter%2014%20-%20Introduction%20to%20Classes%20-%20Study%20Guide.md)
- [ ] Thu Jan 14: [14.9 to the end of chapter 14](Chapter%2014/Chapter%2014%20-%20Introduction%20to%20Classes%20-%20Study%20Guide.md)
- [ ] Fri Jan 15: [chapter 15](Chapter%2015/Chapter%2015%20-%20More%20on%20Classes%20-%20Study%20Guide.md)
- [ ] **Sat Jan 16, build:** [`week3_bank_account`](Weekly%20Practice%20Builds/week3_bank_account/)
=======
- [ ] Mon Jan 11: 12.7 to the end of chapter 12
- [ ] Tue Jan 12: chapter 13
- [ ] Wed Jan 13: lessons 14.1-14.8
- [ ] Thu Jan 14: 14.9 to the end of chapter 14
- [ ] Fri Jan 15: chapter 15
- [ ] **Sat Jan 16, build:** [`week3_bank_account`](cpp-builds/week3_bank_account/)
>>>>>>> 772295c76a18aebb34852b6c84fee4eb5239c1bd
- [ ] Sun Jan 17: review

**Build practises:** constructors, `const` member functions, `enum class`,
static members.
**Done when:** all 17 checks print PASS.

**Before moving on:** can you explain references vs. pointers, and why a
constructor exists?

## Week 4: Arrays, memory and operators (Jan 18-24)

- [ ] Mon Jan 18: chapter 16
- [ ] Tue Jan 19: chapter 17
- [ ] Wed Jan 20: chapters 18-19
- [ ] Thu Jan 21: chapter 20
- [ ] Fri Jan 22: chapter 21
<<<<<<< HEAD
- [ ] **Sat Jan 23, build:** [`week4b_mini_vector`](Weekly%20Practice%20Builds/week4b_mini_vector/), part 1
- [ ] **Sat Jan 23, build:** [`week4a_tic_tac_toe`](Weekly%20Practice%20Builds/week4a_tic_tac_toe/)
=======
- [ ] **Sat Jan 23, build:** [`week4b_mini_vector`](cpp-builds/week4b_mini_vector/), part 1
- [ ] **Sat Jan 23, build:** [`week4a_tic_tac_toe`](cpp-builds/week4a_tic_tac_toe/)
>>>>>>> 772295c76a18aebb34852b6c84fee4eb5239c1bd
- [ ] Sun Jan 24: review

**Builds practise:** `new[]` and `delete[]`, deep copying, operator overloading;
then `std::array` and loops.
**Done when:** the mini vector passes its 10 part 1 checks, and tic-tac-toe
passes its 11 checks and plays a full game.
**Short on time?** Do the mini vector first. Monday's work builds on it.

**Before moving on:** can you explain why copying a class that owns memory can
go wrong?

## Week 5: Ownership, inheritance and files (Jan 25-31)

- [ ] Mon Jan 25: chapter 22
<<<<<<< HEAD
- [ ] **Mon Jan 25, build:** [`week4b_mini_vector`](Weekly%20Practice%20Builds/week4b_mini_vector/), part 2 (move support)
=======
- [ ] **Mon Jan 25, build:** [`week4b_mini_vector`](cpp-builds/week4b_mini_vector/), part 2 (move support)
>>>>>>> 772295c76a18aebb34852b6c84fee4eb5239c1bd
- [ ] Tue Jan 26: chapters 23-24
- [ ] Wed Jan 27: chapter 25
- [ ] Thu Jan 28: chapters 26-27
- [ ] Fri Jan 29: chapter 28
<<<<<<< HEAD
- [ ] **Sat Jan 30, build:** [`week5_expense_tracker`](Weekly%20Practice%20Builds/week5_expense_tracker/), add and list working
- [ ] **Sun Jan 31, build:** [`week5_expense_tracker`](Weekly%20Practice%20Builds/week5_expense_tracker/), remove, totals and saving
=======
- [ ] **Sat Jan 30, build:** [`week5_expense_tracker`](cpp-builds/week5_expense_tracker/), add and list working
- [ ] **Sun Jan 31, build:** [`week5_expense_tracker`](cpp-builds/week5_expense_tracker/), remove, totals and saving
>>>>>>> 772295c76a18aebb34852b6c84fee4eb5239c1bd

**Builds practise:** move semantics, then everything together with little help.
**Done when:** the mini vector passes all 15 checks with `testMoves` set to
`true`, and you can tick off the "Done means" list in the expense tracker's
`main.cpp`.

---

## If you fall behind

Spend an extra day or two wherever a "before moving on" answer is no, even if
the end date slips. Weeks 3 to 5 depend heavily on pointers and classes.

## After Jan 31

- [ ] Pick one project you care about and code 30-60 minutes most days
- [ ] Around Feb 8: rewrite the mini vector from an empty file
- [ ] Study whatever you had to look up during the capstone
