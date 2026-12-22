# Learning Path

The order I'm implementing the scaffolded projects in, and why. Every one of
them is pseudocode plus a test suite. Each project's own `docs/TODO.md` says
what to build first. This file only sequences the projects.

| # | Project | Learning | Plan | Spec |
|---|---|---|---|---|
| 0 | Setup | WSL2, g++/CMake, Python venvs | below | — |
| 1 | [Hardware-Check](Projects/Hardware-Check) | C++ fundamentals, memory, OS/networking; Go later | `WEEKLY_PLAN.md`, ~36 sessions | GoogleTest + `go test` |
| 2 | [Stocks](Projects/Stocks) | Python, pandas, classical ML (Ridge, RF, GB) | `docs/TODO.md` § Scaffold | `pytest`, textbook examples |
| 3 | [League-ML](Projects/League-ML) | PyTorch, neural networks | `WEEKLY_PLAN.md`, ~33 weeks + 4 scaffold sessions | `pytest` |

Running alongside, not part of the sequence: House-App Phase 0 (household
tasks, no code) and Jobs-Web-App (in daily use).

---

## Why this order

- **C++ first** is how school taught it, and it is the right base. Manual
  memory, pointers and the OS boundary make everything later easier to read.
- **Stocks before League-ML.** Classical ML before neural networks. Stocks'
  pipeline is the floor League-ML's networks are measured against
  (logistic regression, `cross_validate`, honest splits). League-ML's
  `evaluate.py` is modelled on Stocks', so doing Stocks first means the
  second one is review.
- Each project ends on a skill the next one needs: Hardware-Check ends with
  Go/Python calling a subprocess and parsing JSON, Stocks ends with an
  sklearn pipeline, and League-ML starts from that pipeline's shape.

## Things to watch

1. **Setup is real work.** Hardware-Check reads Linux `/proc` files, so it
   needs WSL2. Neither WSL2 nor Go is installed on this machine yet. Budget
   the first session for: install WSL2 (Ubuntu), `g++`, `cmake`, `valgrind`,
   and check that `cmake -S cpp -B cpp/build && ctest` runs. Leave the Go
   install until the Go ramp-up session (Hardware-Check Session 20).
2. **Keep Go behind the C++.** Hardware-Check is two new things at once.
   `WEEKLY_PLAN.md` already does the C++ milestones (system info, memory
   sandbox, smart-pointer refactor) before Go. Don't reorder that.
3. **Reading for Stocks can overlap Hardware-Check.** Reading isn't coding,
   and at one session a week the three projects add up to well over a year.
   Read and summarise the new edition on evenings while Hardware-Check is the
   weekend project, so Stocks starts with the reading already done.
4. **The new edition versus the tests.** `tests/test_finance.py` asserts
   worked examples from the **9th Canadian Edition**, and
   `docs/formula-reference.md` cites its chapters. Chapter and example numbers
   will move in a newer edition. Plan:
   - Write new summaries next to the existing ones in `References/Stocks/`
     (Chapters 1–14 exist for 9CE; the code uses 1–12).
   - Update `formula-reference.md`'s chapter citations to the new edition.
   - Keep each test's numbers unless the new edition changes that example's
     figures. A formula doesn't change between editions; the page number does.
5. **The repo is public.** Get the textbook legitimately (library, purchase,
   course access). Name the full PDF so it matches the ignore rule
   `References/**/*Full Textbook*.pdf`, or it will be committed. Your own
   chapter summaries are fine to commit.
6. **Job search trade-off.** Stocks and League-ML are the closest match to ML
   and MLOps roles, and they come last. That's fine if it is deliberate. If
   applications need a fresh ML project sooner, Stocks' finance module is
   self-contained and could start in parallel with Hardware-Check's Go half.

## Where to learn

One habit for every session: read the matching lesson, write a tiny program
in a scratch folder, then do the real task. W3Schools is fine for a quick
syntax lookup, but too shallow on memory and ownership to learn from.

**C++ (Hardware-Check, Parts 2-5)**
- [learncpp.com](https://www.learncpp.com) — the main course. Free and modern.
  - Sessions 2-3: the pointers and references chapter, then "Dynamic memory
    allocation with new and delete".
  - Part 5 (`#MEM-2`/`#MEM-3`): the move semantics and smart pointers chapter.
- [cppreference.com](https://en.cppreference.com) — the reference. Look things up here; don't learn from it.
- [godbolt.org](https://godbolt.org) — try a snippet in the browser. Valgrind
  and ASan still need a local WSL build.
- [Exercism C++ track](https://exercism.org/tracks/cpp) — optional extra reps, with tests.
- [OSTEP](https://pages.cs.wisc.edu/~remzi/OSTEP/) — free OS book: memory,
  processes, the `/proc` side (Part 3).
- [Beej's Guide to Network Programming](https://beej.us/guide/bgnet/) — sockets, read before Part 6.

**Go (Hardware-Check, Session 20 onward)**
- [A Tour of Go](https://go.dev/tour) — first.
- [Go by Example](https://gobyexample.com) — reference while writing the probes.

**Python and classical ML (Stocks)**
- [The Python Tutorial](https://docs.python.org/3/tutorial/) — language refresh.
- [scikit-learn User Guide](https://scikit-learn.org/stable/user_guide.html) —
  Pipelines, `cross_validate`, `TimeSeriesSplit`.
- *Hands-On Machine Learning* (Géron), Part I — optional book.
- The textbook (new edition) — chapter summaries go in `References/Stocks/`.

**Neural networks (League-ML)**
- [PyTorch tutorials: Learn the Basics](https://pytorch.org/tutorials/beginner/basics/intro.html)
- [Karpathy, Neural Networks: Zero to Hero](https://karpathy.ai/zero-to-hero.html) —
  builds backprop and training loops by hand; pairs with writing `train.py`.

## Per-stage done-when

- **Hardware-Check:** `hwcheck` produces a full report with real C++
  telemetry, the four memory demos are verified under ASan and Valgrind, and
  the README has the raw-pointer versus smart-pointer comparison.
- **Stocks reading:** summaries for the chapters the code uses, and
  `formula-reference.md` cites the new edition.
- **Stocks:** `pytest` is green, `run.py demo` prints an evaluation table,
  and #ML-3 (beat "predict zero") has an answer, positive or not.
- **League-ML:** the canary is clean, real matches are ingested, and one
  network is compared against the logistic floor across seeds (#EVAL-3).

Stocks has no weekly plan yet. Write one at the start of stage 2, the same
way the other two have one, once the reading shows how long each chapter's
code takes.
