package netdiag

// Shared JSON contract between the C++ engine and the Go side.
//
// Plumbing, not a learning exercise. This file names the top-level keys both
// languages agree on, merges the engine report with the probe results, and
// defines the Analysis shape the report writer prints. The C++ side of the
// contract lives in cpp/include/sysdiag/telemetry_json.hpp. If you add a field
// on either side, update the matching comment on the other.

import "maps"

// Top-level keys in sysdiag_engine's JSON output. Must match
// cpp/src/telemetry_json.cpp's build_report().
const (
	SystemKey        = "system"
	MemorySandboxKey = "memory_sandbox"
)

// Top-level keys the Go probes add.
const (
	PingKey     = "ping"
	DNSKey      = "dns"
	PortScanKey = "port_scan"
)

// Analysis is what the Gemini step produces and what WriteReport prints.
// Section 5.3: summary, likely cause(s), suggested fix(es), rough severity.
// The analyzer package's response schema (#AI-1) must agree with these JSON
// tags; analyzer/prompt_test.go has a test for exactly that.
type Analysis struct {
	Summary  string   `json:"summary"`
	Causes   []string `json:"causes"`
	Fixes    []string `json:"fixes"`
	Severity string   `json:"severity"`
}

// MergeTelemetry combines the engine's report with the probe results into the
// one payload the analyzer sends to Gemini. A nil probe result (not run, or
// failed and handled upstream) is left out rather than included as null, so
// the prompt never asks Gemini to reason about data that was never collected.
//
// The engine report stays a map, not a struct. The Go side passes it through
// untouched, so mirroring every C++ field in a Go struct would be a second
// copy of the contract to keep in sync, for no gain.
func MergeTelemetry(engineReport map[string]any, ping *PingResult, dns *DNSResult, portScan *PortScanResult) map[string]any {
	merged := make(map[string]any, len(engineReport)+3)
	maps.Copy(merged, engineReport) // copy: never mutate the caller's map
	if ping != nil {
		merged[PingKey] = ping
	}
	if dns != nil {
		merged[DNSKey] = dns
	}
	if portScan != nil {
		merged[PortScanKey] = portScan
	}
	return merged
}
