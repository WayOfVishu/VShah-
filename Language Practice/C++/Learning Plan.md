# C++ Learning Plan: Dec 28 to Jan 31

Five weeks through [LearnCpp](https://www.learncpp.com/), at about 3-4 hours
per weekday. New material Monday to Friday, a build on Saturday, a light
review on Sunday.

The builds are starter projects in the `cpp-builds` folder. Keep this file next
to that folder so the links work. Setup help is in
[cpp-builds/README.md](cpp-builds/README.md).

## At a glance

| Week | Chapters | Weekend build |
|---|---|---|
| 1: Dec 28-Jan 3 | 0-6 | [Unit converter](cpp-builds/week1_unit_converter/) |
| 2: Jan 4-10 | 7-11, F.1, 12.1-12.6 | [Guessing game](cpp-builds/week2_guessing_game/) |
| 3: Jan 11-17 | 12.7-15 | [Bank account](cpp-builds/week3_bank_account/) |
| 4: Jan 18-24 | 16-21 | [Tic-tac-toe](cpp-builds/week4a_tic_tac_toe/) and [mini vector](cpp-builds/week4b_mini_vector/) |
| 5: Jan 25-31 | 22-28 | [Expense tracker](cpp-builds/week5_expense_tracker/) (capstone) |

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

- [ ] Mon Dec 28: chapters 0-1
- [ ] Tue Dec 29: chapter 2
- [ ] Wed Dec 30: chapter 3
- [ ] Thu Dec 31: chapter 4
- [ ] Fri Jan 1: chapters 5-6
- [ ] **Sat Jan 2, build:** [`week1_unit_converter`](cpp-builds/week1_unit_converter/)
- [ ] Sun Jan 3: review

**Build practises:** functions, header files, `constexpr`, `if`, the debugger.
**Done when:** all four conversions match the examples in the headers, and an
invalid menu choice gets a message.

**Before moving on:** can you write a multi-file program and find a bug with
the debugger?

## Week 2: Control flow and functions (Jan 4-10)

- [ ] Mon Jan 4: chapter 7
- [ ] Tue Jan 5: chapter 8
- [ ] Wed Jan 6: chapters 9-10
- [ ] Thu Jan 7: chapter 11 and F.1
- [ ] Fri Jan 8: lessons 12.1-12.6
- [ ] **Sat Jan 9, build:** [`week2_guessing_game`](cpp-builds/week2_guessing_game/)
- [ ] Sun Jan 10: review

**Build practises:** loops, input validation, templates, references.
**Done when:** you can play several rounds in a row, and none of the bad inputs
listed in `main.cpp` break it.

## Week 3: Pointers and classes (Jan 11-17)

- [ ] Mon Jan 11: 12.7 to the end of chapter 12
- [ ] Tue Jan 12: chapter 13
- [ ] Wed Jan 13: lessons 14.1-14.8
- [ ] Thu Jan 14: 14.9 to the end of chapter 14
- [ ] Fri Jan 15: chapter 15
- [ ] **Sat Jan 16, build:** [`week3_bank_account`](cpp-builds/week3_bank_account/)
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
- [ ] **Sat Jan 23, build:** [`week4b_mini_vector`](cpp-builds/week4b_mini_vector/), part 1
- [ ] **Sat Jan 23, build:** [`week4a_tic_tac_toe`](cpp-builds/week4a_tic_tac_toe/)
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
- [ ] **Mon Jan 25, build:** [`week4b_mini_vector`](cpp-builds/week4b_mini_vector/), part 2 (move support)
- [ ] Tue Jan 26: chapters 23-24
- [ ] Wed Jan 27: chapter 25
- [ ] Thu Jan 28: chapters 26-27
- [ ] Fri Jan 29: chapter 28
- [ ] **Sat Jan 30, build:** [`week5_expense_tracker`](cpp-builds/week5_expense_tracker/), add and list working
- [ ] **Sun Jan 31, build:** [`week5_expense_tracker`](cpp-builds/week5_expense_tracker/), remove, totals and saving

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
