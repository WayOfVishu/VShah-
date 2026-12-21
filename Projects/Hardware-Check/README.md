# System & Network Diagnostics Toolkit

A modular diagnostics CLI. A **C++ engine** reads live system and memory
telemetry and hosts a deliberately instrumented memory-bug sandbox. A **Go
layer** runs the network diagnostics, runs the C++ binary as a subprocess,
and sends the combined telemetry to the **Gemini API** for a plain-language
summary and recommendations.

C++ is the main language and the point of the project (the memory work). Go
replaces the original Python layer as of 2026-12-21: see
`docs/project-charter.md` Section 14, Open Decision #5.

This is a solo learning project first and a portfolio piece second. See
`docs/project-charter.md` for the full scope, constraints, and the reasoning
behind every scoping decision. Task tracking lives in `docs/TODO.md` and
`docs/working-plan.md`.

**Working 3-4 hours/week?** [`WEEKLY_PLAN.md`](WEEKLY_PLAN.md) breaks the
whole project into session-sized steps at that pace. Start there.

**Status: 🚧 in progress.** Repo scaffolding, plus the fully built "trivial
plumbing" and "beyond current skill baseline" pieces, are done (see
`docs/project-charter.md` Section 16). The C++ memory-management core and the
Go networking modules are the open work.

## Architecture

```
                 ┌───────────────────────────────┐
                 │  C++ Engine (libsysdiag)      │
                 │  /proc reads -> SystemSnapshot│
                 │  MemorySandbox (raw ptr demos)│
                 │  -> JSON on stdout            │
                 └───────────────┬───────────────┘
                                 │ subprocess (go/netdiag/engine.go)
                 ┌───────────────▼───────────────┐
                 │  Go orchestrator (netdiag)    │
                 │  ping / DNS / port-scan probes│
                 │  merge -> one telemetry map   │
                 └───────────────┬───────────────┘
                                 │
                 ┌───────────────▼───────────────┐
                 │  Gemini analyzer (analyzer)   │
                 │  structured prompt -> API call│
                 │  -> summary / causes / fixes  │
                 └───────────────┬───────────────┘
                                 │
                       go/cmd/hwcheck (CLI report)
```

## Repo layout

```
Hardware-Check/
├── go.mod                  # Go module "hwcheck"
├── cpp/                    # C++20, CMake: the memory-management learning core
│   ├── CMakeLists.txt
│   ├── include/sysdiag/
│   ├── src/
│   └── tests/              # GoogleTest
├── go/
│   ├── cmd/hwcheck/        # CLI entry point (built)
│   ├── netdiag/            # config, JSON contract, report writer (built);
│   │                       # ping/dns/port-scan probes + engine runner (#TODO)
│   └── analyzer/           # Gemini client (built); prompt, call, parse (#TODO)
├── data/
│   ├── reports/            # gitignored: exported reports
│   └── cache/              # gitignored: for a Gemini response cache, if you add one (#AI-2)
└── docs/
    ├── project-charter.md  # full spec
    ├── working-plan.md     # 12-week schedule
    └── TODO.md             # detailed, checkable task list
```

Go tests live next to the code they test (`*_test.go`), per Go convention.

## Setup

Everything builds and runs inside **WSL2**. The C++ engine reads `/proc`, and
the ping probe uses Linux `ping` flags. See `docs/project-charter.md`
Section 14, Open Decision #2.

**C++ side:**

```bash
cmake -S cpp -B cpp/build -DCMAKE_BUILD_TYPE=Debug
cmake --build cpp/build
```

**Go side** (Go 1.24+; install from <https://go.dev/dl/>, because Ubuntu
22.04's apt `golang-go` is too old):

```bash
go mod tidy                # first time only: fetches google.golang.org/genai, writes go.sum
cp .env.example .env       # fill in a free Gemini API key
go test ./...              # plumbing tests run; stub tests are skipped
```

## Running

From `Projects/Hardware-Check`:

```bash
go run ./go/cmd/hwcheck                        # full pass: telemetry + Gemini analysis
go run ./go/cmd/hwcheck --raw                  # also print raw merged telemetry JSON
go run ./go/cmd/hwcheck --no-ai                # skip the Gemini call (dev/rate-limit friendly)
go run ./go/cmd/hwcheck --export json          # write a report under data/reports/
go run ./go/cmd/hwcheck --memory-demo leak     # opt into one C++ memory-bug demo
```

Or `go build -o hwcheck ./go/cmd/hwcheck` once, then `./hwcheck --raw`.

Every function still stubbed in `docs/TODO.md` returns
`netdiag.ErrNotImplemented` with its task ID. hwcheck prints
`Not implemented yet: ...` and exits 1. That's expected until each phase
lands, not a bug in the scaffolding. Each stub has a `Pseudocode:` comment
block under its design questions, so you can start from an outline.

## Memory-safety verification

Use both tools, not just one. They catch different bug classes and sometimes
disagree, which is itself instructive:

```bash
cmake -S cpp -B cpp/build -DCMAKE_BUILD_TYPE=Debug -DENABLE_ASAN=ON
cmake --build cpp/build
./cpp/build/sysdiag_engine --memory-demo=all

valgrind --leak-check=full ./cpp/build/sysdiag_engine --memory-demo=all
```

## Scope

- **In scope (v1):** CLI diagnostics: CPU/memory/disk telemetry, the raw-
  pointer memory sandbox (later refactored to smart pointers), ping/DNS/
  port-scan network checks, Gemini-generated summary.
- **Explicitly out of scope (v1):** desktop GUI (Phase 7+), full cross-
  platform support, raw packet capture, kernel-level anything.

See `docs/project-charter.md` Section 3 for the full list and reasoning.

## Results / known limitations

<!-- TODO: fill in once the pipeline runs end-to-end — e.g. real
     Valgrind/ASan output from the memory sandbox, real port-scan/ping
     numbers, how the smart-pointer refactor changed things. No inflated
     or placeholder claims in the final version — same rule as
     Projects/League-ML/README.md. -->

_Not yet available. See `docs/TODO.md` for current progress._
