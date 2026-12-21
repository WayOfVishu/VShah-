package netdiag

// DNS resolution timing, project-charter.md Section 5.2.
//
// TODO (Phase 3, docs/TODO.md #NET-2). Primary learning objective
// (project-charter.md Section 2: "DNS resolution ... by implementing them").
//
// Unlike ping.go, this needs no subprocess: Go's net package resolves names
// itself. The resolution call is one line. The interesting part is timing it
// correctly, and deciding what "the result" means when a name resolves to
// more than one address.
//
// Design questions:
//  1. net.LookupHost returns []string; net.DefaultResolver.LookupIPAddr(ctx,
//     host) returns []net.IPAddr and honours ctx. Both return IPv4 and IPv6
//     addresses. Which fits "resolution timing" better, and why might you
//     want every address rather than only the first?
//  2. What are you timing: the wall-clock cost of one call (time.Now /
//     time.Since), or caching behaviour? Call it twice in a row for the same
//     host: is the second call suspiciously fast, and whose cache is that?
//     Go has two resolvers, pure Go and cgo (the system's libc), selected by
//     GODEBUG=netdns=go or netdns=cgo. Try both. The charter doesn't require
//     detecting caching, but it's worth understanding while you're here.
//  3. A name that doesn't resolve returns a *net.DNSError (errors.As; look at
//     its IsNotFound and IsTimeout fields). Return that as an error, or as a
//     result with Resolved: false? Same question as ping.go's design question
//     2. Be consistent with what you decided there.

import (
	"context"
	"fmt"
)

// DNSResult is the "dns" section of the merged telemetry.
type DNSResult struct {
	Hostname   string   `json:"hostname"`
	Resolved   bool     `json:"resolved"`
	DurationMs float64  `json:"duration_ms"`
	Addresses  []string `json:"addresses"`
}

// MeasureDNS resolves hostname and reports how long it took and what it
// resolved to.
func MeasureDNS(ctx context.Context, hostname string) (*DNSResult, error) {
	// Pseudocode:
	//   start := time.Now()
	//   addrs, err := net.DefaultResolver.LookupIPAddr(ctx, hostname)
	//   ms := float64(time.Since(start).Microseconds()) / 1000
	//   if err != nil: var dnsErr *net.DNSError; errors.As(err, &dnsErr) tells
	//       not-found from timeout -> Resolved: false, or return the error (q3,
	//       consistent with MeasurePing)
	//   collect every addr.IP.String() into Addresses (q1)
	//   return &DNSResult{Hostname, Resolved: true, DurationMs: ms, Addresses}, nil
	return nil, fmt.Errorf("MeasureDNS: %w, see docs/TODO.md #NET-2", ErrNotImplemented)
}
