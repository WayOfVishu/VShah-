package netdiag

// Runs the compiled C++ engine as a subprocess and parses its JSON stdout.
//
// TODO (Phase 4, docs/TODO.md #NET-4). Secondary learning objective
// (project-charter.md Section 2: "multi-language IPC ... and structured data
// exchange"). This is the one boundary between the two languages. Take it
// seriously even though it's "only" os/exec: everything that can go wrong at
// a process boundary is what Section 6 (Reliability) and Section 10's
// "subprocess/IPC hangs or truncates" risk are about.
//
// Design questions:
//  1. exec.CommandContext gives you stdout and stderr separately (point
//     cmd.Stdout and cmd.Stderr at two bytes.Buffer values) plus an exit
//     status (an *exec.ExitError from cmd.Run). cpp/src/main.cpp writes JSON
//     to stdout, error text to stderr, and exits non-zero on failure. Re-read
//     its comment on why, then decide what RunEngine does with each signal.
//  2. What if enginePath doesn't exist (the binary was never built)? That is
//     a different failure from "the binary ran and exited non-zero"
//     (errors.Is(err, fs.ErrNotExist) is one way to tell). Should the caller
//     be able to tell them apart? If yes, how: a sentinel error, a custom
//     error type?
//  3. sysdiag_engine should finish in well under a second (Section 6,
//     Performance). What context.WithTimeout value catches a hang without
//     flagging a slow but fine run as broken?
//  4. json.Unmarshal fails if the C++ side ever prints something that isn't
//     valid JSON (a stray debug print, a partial write). Same as a non-zero
//     exit, or different? Also: the engine promises exactly one JSON value.
//     Unmarshal enforces that; a json.Decoder reading one value does not.
//     And numbers in a map[string]any decode as float64: does any field the
//     engine emits need json.Decoder.UseNumber?

import (
	"context"
	"fmt"
)

// RunEngine invokes sysdiag_engine at enginePath and returns its parsed JSON.
//
// memoryDemo: when non-empty, passed through as --memory-demo=<value> (see
// cpp/src/main.cpp's usage comment for valid values). Leave it empty for a
// normal pass; memory_sandbox.hpp's design question 2 says why it's opt-in.
//
// enginePath is a parameter, not read from global config, so a test can point
// it at a fake engine. See engine_test.go.
func RunEngine(ctx context.Context, enginePath, memoryDemo string) (map[string]any, error) {
	// Pseudocode:
	//   ctx, cancel := context.WithTimeout(ctx, <your limit, q3>); defer cancel()
	//   args := nil; if memoryDemo != "": args = ["--memory-demo=" + memoryDemo]
	//   cmd := exec.CommandContext(ctx, enginePath, args...)
	//   var stdout, stderr bytes.Buffer; cmd.Stdout = &stdout; cmd.Stderr = &stderr
	//   err := cmd.Run()
	//   errors.Is(err, fs.ErrNotExist) -> "engine not built" error (q2: sentinel?)
	//   ctx.Err() == context.DeadlineExceeded -> "engine hung" error
	//   *exec.ExitError -> error that includes stderr's text (q1)
	//   var out map[string]any
	//   json.Unmarshal(stdout.Bytes(), &out) fails -> "engine printed invalid JSON" (q4)
	//   return out, nil
	return nil, fmt.Errorf("RunEngine: %w, see docs/TODO.md #NET-4", ErrNotImplemented)
}
