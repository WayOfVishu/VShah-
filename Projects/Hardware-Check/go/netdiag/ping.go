package netdiag

// ICMP latency check (avg/min/max), project-charter.md Section 5.2.
//
// TODO (Phase 3, docs/TODO.md #NET-1). One of the project's primary learning
// objectives (project-charter.md Section 2: "networking fundamentals ... by
// implementing them, not just describing them").
//
// Design decision already made for you, so you don't rediscover it the hard
// way: this shells out to the system `ping` command with os/exec instead of
// opening a raw ICMP socket. A raw socket needs elevated privileges on most
// default Linux setups (root, CAP_NET_RAW, or a net.ipv4.ping_group_range
// sysctl change). Section 3 scopes out anything that needs elevated
// privileges, and the system `ping` binary already holds the one privilege
// needed, so you get the ICMP round trip without needing it yourself.
//
// What you're building: run `ping -c <count> <host>` (Linux/WSL2 flags, NOT
// the same as Windows' ping.exe) with exec.CommandContext, capture stdout,
// and turn it into avg/min/max latency.
//
// Design questions:
//  1. Two ways to get avg/min/max: parse ping's summary line
//     (`rtt min/avg/max/mdev = ...`), or parse each `time=X ms` line and
//     compute them yourself (strings + strconv.ParseFloat, or regexp). The
//     second is more code but doesn't depend on the summary line format,
//     which varies between ping versions. Pick one and note why.
//  2. `ping` exits with status 1 when no reply arrives, so cmd.Output()
//     returns an *exec.ExitError. Is that an error from MeasurePing, or a
//     normal result with Reachable: false? Go's (result, error) return makes
//     you decide explicitly. Section 6 says one bad reading must not crash
//     the whole run: which choice makes that easier for cmd/hwcheck?
//  3. The ctx you are handed can carry a deadline (context.WithTimeout).
//     What does exec.CommandContext do to the ping process when it expires,
//     and what should MeasurePing return then?
//
// Reference: the os/exec package docs; `man ping` (inside WSL2).

import (
	"context"
	"fmt"
)

// PingResult is the "ping" section of the merged telemetry. Add whatever the
// failure case needs (design question 2), for example an error string.
type PingResult struct {
	Host      string  `json:"host"`
	Reachable bool    `json:"reachable"`
	AvgMs     float64 `json:"avg_ms"`
	MinMs     float64 `json:"min_ms"`
	MaxMs     float64 `json:"max_ms"`
}

// MeasurePing sends count ICMP echoes to host and reports latency in ms.
func MeasurePing(ctx context.Context, host string, count int) (*PingResult, error) {
	// Pseudocode:
	//   cmd := exec.CommandContext(ctx, "ping", "-c", strconv.Itoa(count), host)
	//   out, err := cmd.Output()
	//   if ctx.Err() != nil: return the deadline error (q3)
	//   if err is an *exec.ExitError (no reply): return &PingResult{Host: host,
	//       Reachable: false}, nil   -- or an error; your call (q2)
	//   parse out (q1): either the "rtt min/avg/max/mdev = a/b/c/d ms" summary line,
	//       or every "time=X ms" line -> min, avg, max yourself
	//   return &PingResult{Host, Reachable: true, AvgMs, MinMs, MaxMs}, nil
	return nil, fmt.Errorf("MeasurePing: %w, see docs/TODO.md #NET-1", ErrNotImplemented)
}
