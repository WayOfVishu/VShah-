package netdiag

// Basic TCP port scan over a configurable range, project-charter.md
// Section 5.2.
//
// TODO (Phase 3, docs/TODO.md #NET-3). Primary learning objective
// (project-charter.md Section 2: "sockets ... by implementing them"). This is
// the module that most directly exercises socket programming. Keep Beej's
// Guide (Section 11) open: Go's net package wraps the same socket/connect
// calls it describes.
//
// Constraint already locked in (Section 3): TCP connect scanning only. No raw
// sockets, no elevated privileges. That means net.DialTimeout("tcp", ...) or
// a net.Dialer with DialContext, and nothing lower-level.
//
// Design questions:
//  1. A failed dial returns an error, but not all failures mean the same
//     thing. "Connection refused" (errors.Is(err, syscall.ECONNREFUSED))
//     means closed: the host answered. A timeout (a net.Error whose
//     Timeout() is true) usually means filtered: nothing answered. Does the
//     result need to tell those apart, or is "not open" enough?
//  2. Every closed or filtered port costs one dial before you move on. For
//     100 ports with a 1-second timeout each, what is the worst-case time
//     scanned one at a time? Is that acceptable, or does it push you toward
//     goroutines? Go makes concurrency cheap to write and easy to get wrong:
//     appending to one shared slice from many goroutines is a data race. A
//     sync.Mutex, or a channel that collects results, fixes it; a buffered
//     channel used as a semaphore caps how many dials run at once.
//     Get a correct SEQUENTIAL version working first. Then, if you add
//     goroutines, run `go test -race ./...`. Debugging socket logic and
//     concurrency logic at the same time is a bad time.
//  3. What dial timeout balances "don't wait forever on a filtered port"
//     against "don't report a slow but open port as closed"? There's no single
//     right answer. Pick one and say why in a comment.
//  4. Should the default target be localhost, or is scanning any host the
//     caller supplies a concern worth a comment here (rate limits, being
//     mistaken for reconnaissance against a host that isn't yours)?
//
// Whatever you decide: Close() every connection that does succeed.

import (
	"context"
	"fmt"
)

// PortScanResult is the "port_scan" section of the merged telemetry.
type PortScanResult struct {
	Host         string `json:"host"`
	OpenPorts    []int  `json:"open_ports"`
	ScannedCount int    `json:"scanned_count"`
}

// ScanPorts tries a TCP connection to every port in [start, end) on host.
func ScanPorts(ctx context.Context, host string, start, end int) (*PortScanResult, error) {
	// Pseudocode (sequential first, q2):
	//   validate: 1 <= start < end <= 65536, else an error
	//   dialer := net.Dialer{Timeout: <your timeout, q3>}
	//   open := []int{}
	//   for port := start; port < end; port++:
	//       if ctx.Err() != nil: stop and return what you have, or the error
	//       conn, err := dialer.DialContext(ctx, "tcp",
	//                        net.JoinHostPort(host, strconv.Itoa(port)))
	//       if err == nil: conn.Close(); open = append(open, port)
	//       (optional, q1: ECONNREFUSED = closed, Timeout() = filtered)
	//   return &PortScanResult{Host: host, OpenPorts: open, ScannedCount: end - start}, nil
	//   Later: goroutines + a buffered-channel semaphore, then `go test -race ./...`
	return nil, fmt.Errorf("ScanPorts: %w, see docs/TODO.md #NET-3", ErrNotImplemented)
}
