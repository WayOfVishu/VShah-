# Consolidated backlog — every open TODO in the repo

One row per Jira task. Everything below is already written down somewhere in
the repo; this file is the flat index so you can work through it creating
issues without hopping between four documents.

**88 tasks: 6 setup, 21 Hardware-Check, 23 Stocks, 27 League-ML, 11 jira-sync.**

Source of truth stays in each project's own `docs/TODO.md` — that is where the
design questions, hints and reasoning live, and none of it is duplicated here.
Every row carries a `where` column pointing at the file and line so the Jira
description can just link there rather than copying prose that will drift.

Once `#JIRA-9` works, this file becomes redundant and the tool generates the
board instead. Until then it is done by hand, which is also the honest way to
find out whether the tool is worth building.

---

## Suggested Jira structure

| Jira concept | use it for | values |
|---|---|---|
| **Epic** | phase | `HW Phase 1`, `Stocks Phase 0`, `LML Phase 2`, … |
| **Label** | project | `hardware-check`, `stocks`, `league-ml`, `jira-sync`, `setup` |
| **Label** | tag | the `#TAG`, lowercased — e.g. `mem-t1` |

That tag label is the one that matters: it is what `#JIRA-8` will match on to
avoid creating duplicates. Adding it by hand now means the tool has something
to find later, instead of you re-tagging 80-odd issues after the fact. If you skip
it, pick your idempotency strategy first and make sure it works with whatever
you did instead.

Issue type `Task` throughout, except where noted. Nothing here is a `Bug` —
none of it is broken, it is unbuilt.

---

## Setup — connect to Jira at all

Do these first; six tasks, most of them minutes. `#SETUP-5` and `#SETUP-6` are
the only ones with a real decision in them.

| tag | summary | where |
|---|---|---|
| `#SETUP-1` | Create the Jira project and record its key | Jira UI → note the key, e.g. `VS` |
| `#SETUP-2` | Generate an Atlassian API token | [id.atlassian.com](https://id.atlassian.com/manage-profile/security/api-tokens) |
| `#SETUP-3` | Create the `jira` venv and install its requirements | `Virtual Environments/Requirements/jira.txt` |
| `#SETUP-4` | Fill in `.env` from `.env.example` | `Tools/Jira-Sync/.env` |
| `#SETUP-5` | Decide: one Jira project for everything, or one per repo project? | see below |
| `#SETUP-6` | Decide the epic/label scheme and create the epics | see the table above |

**`#SETUP-4` is mostly done.** `.env` exists with `JIRA_EMAIL` filled in;
`JIRA_SITE` and `JIRA_PROJECT_KEY` are `REPLACE-ME` and come from `#SETUP-1`,
and `JIRA_API_TOKEN` is blank waiting for `#SETUP-2`.

Deliberately the same mechanism as the rest of the repo — Hardware-Check hides
`GEMINI_API_KEY` in a `.env`, Stocks does the same, and `config.py` calls
`load_dotenv()` at import (Hardware-Check's Go `config.go` reads `.env` the same way). A second credential
format for one tool would be a small thing to have to remember forever.

Verify the ignore rule with the **exit code**, not the output:
`git check-ignore -q Tools/Jira-Sync/.env && echo ignored`. With `-v` it prints
the matching rule even when that rule is a *negation*, so reading its output as
"there was a match, therefore ignored" gives the wrong answer — a mistake worth
making once, cheaply, here rather than expensively later.

**`#SETUP-5` is the one worth thinking about.** One project with labels keeps a
single backlog and one board, and means cross-project sequencing (C++ before
Stocks) is visible in one place — which matches how you actually plan to work.
Separate projects give each repo project its own board and clean per-project
velocity, at the cost of four places to look. For a solo backlog of 80-odd
items, one project is almost certainly right; `config.JIRA_PROJECT_KEY` is a single
value today, so multiple projects also means changing the tool.

---

## Hardware-Check — 21 tasks

`Projects/Hardware-Check/docs/TODO.md`. Weeks are from `docs/working-plan.md`.
C++ engine + Go layer; Go replaced Python on 2026-12-21 (charter §14, Open
Decision #5). Task IDs are unchanged.

### Epic: HW Phase 1 — C++ core (weeks 3-4)

| tag | summary | where | depends on |
|---|---|---|---|
| `#SYS-1` | Implement `collect_system_snapshot()` — /proc + statvfs telemetry | TODO.md:15 | — |
| `#MEM-1` | Implement the four `MemorySandbox` demos with raw pointers | TODO.md:20 | — |
| `#MEM-T1` | Write the GoogleTest assertions for the sandbox and system info | TODO.md:26 | alongside `#SYS-1`/`#MEM-1` |

`#MEM-1` is the project's stated primary objective — budget real time, and run
ASan and Valgrind continuously rather than once at the end. `#MEM-T1` is what
turns charter §13 from a claim into evidence; do it *with* the implementation,
not after.

### Epic: HW Phase 2 — Refactor (week 5)

| tag | summary | where | depends on |
|---|---|---|---|
| `#MEM-2` | Refactor the sandbox to `unique_ptr`/`shared_ptr`, keeping the raw version | TODO.md:45 | `#MEM-1` |
| `#MEM-3` | Write the before/after refactor comparison in the README | TODO.md:53 | `#MEM-2` |

`#MEM-2` requires keeping the raw-pointer version around — a branch or a second
file. `#MEM-3` needs an actual "before" to diff against, so do not delete it.

### Epic: HW Phase 3 — Go networking (weeks 6-7)

| tag | summary | where | depends on |
|---|---|---|---|
| *(untagged)* | Go ramp-up: Tour of Go + throwaway `os/exec`/`net`/`encoding/json` programs | TODO.md:59 | — |
| `#NET-1` | Implement `MeasurePing()` (`go/netdiag/ping.go`) | TODO.md:64 | Go ramp-up |
| `#NET-2` | Implement `MeasureDNS()` (`go/netdiag/dns.go`) | TODO.md:65 | Go ramp-up |
| `#NET-3` | Implement `ScanPorts()` — sequential first, goroutines after | TODO.md:66 | Go ramp-up |

### Epic: HW Phase 4 — Integration (week 8)

| tag | summary | where | depends on |
|---|---|---|---|
| `#NET-4` | Implement `RunEngine()` — run the C++ binary, parse its JSON | TODO.md:72 | `#SYS-1`, `#MEM-1` |

Testable against the fake-engine shell script before the real binary works, so
it can start earlier than the dependency suggests.

### Epic: HW Phase 5 — Gemini integration (week 9)

| tag | summary | where | depends on |
|---|---|---|---|
| `#AI-1` | Build the prompt and define `ResponseSchema` | TODO.md:80 | — |
| `#AI-2` | Implement `CallGemini()` with retry/backoff on 429 | TODO.md:82 | `#AI-1` |
| `#AI-3` | Implement `ParseAnalysis()` | TODO.md:85 | `#AI-1` |
| `#AI-T1` | Write the assertions for the three `go/analyzer` test files | TODO.md:86 | `#AI-1`–`#AI-3` |

`#AI-2` is the same problem as `#JIRA-4`. Whichever you write second, compare
them — see the through-line note in `Tools/Jira-Sync/docs/TODO.md`.

### Epic: HW Phase 6 — Docs & polish (week 10)

| tag | summary | where |
|---|---|---|
| *(untagged)* | Fill in the README's Results / known-limitations with real numbers | TODO.md:102 |
| *(untagged)* | Confirm `go run ./go/cmd/hwcheck` runs end-to-end on a clean checkout | TODO.md:105 |
| *(untagged)* | Confirm both suites pass clean — `go test`, and ctest with and without ASan | TODO.md:107 |
| *(untagged)* | Re-read charter §13 acceptance criteria and check each off honestly | TODO.md:113 |

### Epic: HW Phase 7 — Desktop GUI (later, not optional)

| tag | summary | where |
|---|---|---|
| *(untagged)* | Scaffold and build the desktop GUI — revisit after Phases 1-6 | TODO.md:118 |

Charter §14 Open Decision 1: confirmed as a real end goal, deferred past the
12-week window. Qt 6 is the default if you want to lock the framework early.
Worth creating as a single placeholder issue now and splitting when you reach
it — not breaking down further today.

### Epic: HW Housekeeping (throughout)

| tag | summary | where |
|---|---|---|
| *(untagged)* | Keep `go/netdiag/schema.go`'s comments in sync when C++ struct fields change | TODO.md:123 |
| *(untagged)* | Decide whether Gemini responses get cached locally during dev | TODO.md:127 |

The dangling `league-ml` cross-references item is **done** (2026-09-10): the
project now exists at `Projects/League-ML`, and the references point at real
files. It stays checked off in the source TODO and has no row here.

---

## Stocks — 23 tasks

`Projects/Stocks/docs/TODO.md`. Ordered by information gained per hour, not
difficulty — keep that ordering when you build the board.

### Epic: Stocks Phase 0 — somewhere to put the answers

| tag | summary | where |
|---|---|---|
| `#ML-LOG` | Build an experiment log — nothing currently persists results | TODO.md:33 |
| `#ML-LOG-b` | Log the leakage canary result on every run | TODO.md:78 |

Do these before Phase 1. Every Phase 1 item is a comparison, and right now
every result scrolls off the terminal and is gone.

### Epic: Stocks Phase 1 — before you model anything

| tag | summary | where | depends on |
|---|---|---|---|
| `#ML-3` | Add the zero baseline and trailing-return baseline | TODO.md:92 | `#ML-LOG` |
| `#ML-0` | Test whether Gemini sentiment beats the VADER lexicon | TODO.md:98 | `#ML-LOG` |
| `#ML-0b` | Measure whether strict grounding costs accuracy | TODO.md:107 | `#ML-LOG` |
| `#ML-6` | Run the numeric / text / both ablation | TODO.md:116 | `#ML-LOG` |
| *(untagged)* | Run the leakage canary — `py run.py demo`, expect R² ≈ 0 | TODO.md:121 | — |

`#ML-3` is the single most important comparison in the project: if nothing
beats predict-zero, no tuning will fix it. `#ML-0` decides whether the Gemini
API bill buys anything. On `#ML-0b`, a much better *ungrounded* score is
lookahead bias, not skill — do not read it as a reason to ship ungrounded.

### Epic: Stocks Phase 2 — make the pipeline fit the problem

| tag | summary | where |
|---|---|---|
| `#ML-1` | Turn on `sublinear_tf` for the TF-IDF vectorizers | TODO.md:128 |
| `#ML-2` | Tune `svd_components` from the explained-variance knee | TODO.md:131 |
| `#ML-4` | Try `SelectKBest` or raw sparse Ridge instead of SVD | TODO.md:134 |
| `#ML-5` | Add exponential-decay sample weights on `meta_as_of` | TODO.md:137 |

### Epic: Stocks Phase 3 — change the question

| tag | summary | where |
|---|---|---|
| `#ML-8` | Predict the Chapter 8 residual instead of the raw return | TODO.md:144 |
| `#ML-10` | Add quantile regression for an honest interval | TODO.md:150 |
| `#ML-9` | Fit separate models at 1/5/10/21-day horizons | TODO.md:155 |
| `#ML-7` | Try `target_kind="direction"` and compare against the regressor | TODO.md:159 |

`#ML-8` is flagged as the strongest single idea on the list.

### Epic: Stocks Phase 4 — the interesting version

| tag | summary | where | depends on |
|---|---|---|---|
| `#ML-11` | Build a sequence model (LSTM/GRU/temporal CNN) over raw bars | TODO.md:164 | solid tabular baseline |
| *(untagged)* | Switch sentiment to FinBERT | TODO.md:168 | `#ML-6` showing text signal |
| *(untagged)* | Train a cross-sectional model and rank a universe | TODO.md:171 | — |

`#ML-11` is only interesting once there is a number to beat — it is also the
closest thing in this repo to League-ML's `#DL-7` (a GRU over timeline frames),
so whichever you do first makes the other easier.

### Epic: Stocks — non-ML work

| tag | summary | where | depends on |
|---|---|---|---|
| *(untagged)* | Build the frontend — charter §8 | TODO.md:202 | — |
| *(untagged)* | Add a job queue for `/api/predict` | TODO.md:209 | a model worth serving |
| *(untagged)* | Harden `_name_variants` with a real entity list or NER | TODO.md:212 | `#ML-0b` showing a large spread |
| *(untagged)* | Extract article bodies properly with `trafilatura` | TODO.md:220 | `#ML-6` showing text signal |
| *(untagged)* | Expand `resolve.ALIASES` or lean on Yahoo search | TODO.md:223 | — |

Four of these five are explicitly conditional. Create them, but consider a
`blocked` or `conditional` label so they do not read as committed work — three
of them should be *cancelled* if the Phase 1 experiments come back negative,
and that is a good outcome, not a failure.

---

## League-ML — 27 tasks

`Projects/League-ML/docs/TODO.md`. Scaffolded 2026-09-10 from the draft in
`school stuff/league-ml`, with the models moved from XGBoost to neural
networks. Every item is tagged; phases are ordered by what unblocks what, so
`#FEAT-2` sits in Phase 2 ahead of `#FEAT-1`. Last in the stated project
order — create the issues, but nothing here is committed work yet.

### Epic: LML Phase 0 — somewhere to put the answers

| tag | summary | where |
|---|---|---|
| `#EVAL-1` | Build an experiment log — nothing persists results | TODO.md:43 |

### Epic: LML Phase 1 — Ingestion

| tag | summary | where | depends on |
|---|---|---|---|
| `#ING-1` | Implement the rate limiter — both windows at once | TODO.md:66 | — |
| `#ING-2` | Implement `_request()` with retry/backoff on 429/5xx | TODO.md:70 | `#ING-1` |
| `#ING-3` | Implement ingestion checkpointing | TODO.md:75 | — |
| `#ING-4` | Implement the ingestion run — PUUID-first discovery | TODO.md:78 | `#ING-1`–`#ING-3` |

`#ING-2` is the third instance of the retry problem, with `#AI-2` and
`#JIRA-4` — see the through-line note in `Tools/Jira-Sync/docs/TODO.md`.

### Epic: LML Phase 2 — Networks on synthetic data

| tag | summary | where | depends on |
|---|---|---|---|
| `#DL-1` | Read, run, then break the reference training loop | TODO.md:92 | — |
| `#FEAT-2` | Build vocabularies and encodings (ids + multi-hot) | TODO.md:104 | — |
| `#EVAL-2` | Measure the leak — random row split vs match-grouped | TODO.md:110 | `#FEAT-2` |
| `#DL-2` | Build the embedding model | TODO.md:117 | `#FEAT-2` |
| `#DL-3` | Add early stopping and keep the best weights | TODO.md:122 | — |
| `#DL-4` | Regularisation — dropout, weight decay, read the curves | TODO.md:128 | `#DL-3` |
| `#EVAL-3` | Does any network beat logistic regression? | TODO.md:133 | `#EVAL-1`, `#DL-2` |

None of Phase 2 needs a Riot key or real data, so it can run while Phase 1's
long pull does — or before Phase 1 at all.

### Epic: LML Phase 3 — Real features

| tag | summary | where | depends on |
|---|---|---|---|
| `#FEAT-1` | Extract items owned at the snapshot minute | TODO.md:148 | `#ING-4` |
| `#FEAT-4` | Extract per-minute participant frames | TODO.md:154 | `#ING-4` |
| `#FEAT-3` | Materialise timeline tables and build the participant table | TODO.md:159 | `#FEAT-1`, `#FEAT-4` |

### Epic: LML Phase 4 — Networks on real data

| tag | summary | where | depends on |
|---|---|---|---|
| `#EVAL-4` | Learning curves — how many matches each model needs | TODO.md:169 | `#FEAT-3` |
| `#DL-5` | Build the attention model over the ten champions | TODO.md:176 | `#DL-2` |
| `#DL-6` | Calibration — reliability diagram, temperature scaling | TODO.md:182 | — |

### Epic: LML Phase 5 — Recommendations (MVP)

| tag | summary | where | depends on |
|---|---|---|---|
| `#REC-1` | Implement `recommend_items()` — and handle the gold confounder | TODO.md:192 | a trained network |
| `#REC-2` | Implement the `/api/recommend` handler | TODO.md:200 | `#REC-1` |

### Epic: LML Phase 6 — later

| tag | summary | where | depends on |
|---|---|---|---|
| `#DL-7` | Build a GRU over timeline frames | TODO.md:210 | `#FEAT-4` for real data |
| `#REC-3` | Build a three-file frontend | TODO.md:216 | `#REC-2` |
| `#DL-8` | Inspect the learned embeddings | TODO.md:219 | `#DL-2` |

### Epic: LML Housekeeping (throughout)

| tag | summary | where |
|---|---|---|
| `#LML-1` | Real numbers in the README | TODO.md:227 |
| `#LML-2` | Seed-sampling bias paragraph | TODO.md:230 |
| `#LML-3` | Pick the live patch when ingestion starts | TODO.md:234 |
| `#LML-4` | An EDA notebook | TODO.md:238 |

`#EVAL`, `#FEAT` and `#DL` are generic enough that another project will want
them one day — which is `#JIRA-11`'s collision question, now with a concrete
case.

---

## jira-sync — 11 tasks

`Tools/Jira-Sync/docs/TODO.md`. Small and finishable; do not let it grow.

### Epic: Jira Phase 1 — no network yet

| tag | summary | where |
|---|---|---|
| `#JIRA-10` | Parse one TODO.md into tagged items | TODO.md:62 |
| `#JIRA-11` | Parse every configured source, handle tag collisions | TODO.md:68 |
| `#JIRA-6` | Implement `to_adf()` — write the test first | TODO.md:70 |

Start here — no credentials needed, so `#SETUP-1`–`#SETUP-4` are not blockers.

### Epic: Jira Phase 2 — the actual exercise

| tag | summary | where | depends on |
|---|---|---|---|
| `#JIRA-5` | Implement `whoami()` — the auth smoke test | TODO.md:75 | `#SETUP-2`, `#SETUP-4` |
| `#JIRA-1` | Basic auth and one working GET | TODO.md:80 | `#SETUP-4` |
| `#JIRA-2` | One request helper with status codes handled meaningfully | TODO.md:84 | `#JIRA-1` |
| `#JIRA-3` | Pagination via `nextPageToken` on `/search/jql` | TODO.md:90 | `#JIRA-2` |
| `#JIRA-4` | Retry and backoff on 429, honouring `Retry-After` | TODO.md:97 | `#JIRA-2` |

`#JIRA-3` is where the trap lives: `/rest/api/3/search` was removed after
1 Aug 2025 and most examples you will find are wrong.

### Epic: Jira Phase 3 — make it do something

| tag | summary | where | depends on |
|---|---|---|---|
| `#JIRA-7` | Implement `create_issue()` — fields nesting and ADF | TODO.md:103 | `#JIRA-6`, `#JIRA-2`, `#SETUP-1` |
| `#JIRA-8` | Implement `find_issue_for_tag()` and pick a matching strategy | TODO.md:105 | `#JIRA-3` |
| `#JIRA-9` | Implement `sync_todos()`, dry-run by default | TODO.md:108 | `#JIRA-7`, `#JIRA-8`, `#JIRA-11` |

---

## Cross-project sequencing

Your stated order is C++ refresher → Hardware-Check → Stocks, with League-ML
after. Three things cut across it:

**jira-sync Phase 1 needs no credentials and no C++.** `#JIRA-10`, `#JIRA-11`
and `#JIRA-6` are pure functions with tests already scaffolded — a reasonable
warm-up on a day when the C++ refresher has not clicked yet.

**Stocks Phase 0 + `#ML-3` is an afternoon and gates 13,664 lines.** It does
not need the C++ work to finish and it answers whether Stocks is a portfolio
piece or a deletion. Running it before starting Hardware-Check's Phase 1 costs
one afternoon and could remove a whole project from this backlog — which is
worth more than the afternoon.

**League-ML is scaffolded, not started, and should stay that way for now.**
It exists so the plan is written down while it is fresh, not as a fifth
project in flight. The one piece of it worth doing early is `#DL-1` alongside
Stocks' `#ML-11` — both are a first PyTorch training loop, and understanding
one makes the other quicker.

Everything else follows the phases as written.

---

## Counting note

82 of these 88 exist in a source TODO and are reproduced here; the 6
`#SETUP-*` rows exist only in this file. If you want them tracked in the same place
as the rest, they belong in `Tools/Jira-Sync/docs/TODO.md` — but they are
one-time account setup rather than code, so leaving them here is defensible.

**16 of the 82 existing items are untagged** — 8 in Hardware-Check, 8 in
Stocks, 0 in League-ML, 0 in jira-sync. They cannot be matched idempotently by `#JIRA-8`, so
either give them tags in the source TODO before syncing, or accept that those
issues get created once by hand and are never reconciled. Tagging them is maybe
twenty minutes and makes the tool's job simpler — worth doing before `#JIRA-9`
rather than after.

Line numbers are accurate as of writing and **will drift** the moment you edit
a TODO file. They are a convenience for finding the item today, not a
reference to encode into Jira — the tag is the durable identifier, which is the
whole reason `#JIRA-8` matches on it.
