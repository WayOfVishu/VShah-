package netdiag

// Scaffolded test for ScanPorts, skipped until #NET-3 lands (docs/TODO.md).
// The scaffolding (listener, what to assert against) is built; tighten the
// assertions yourself, same split as the production code.

import (
	"context"
	"net"
	"slices"
	"testing"
)

// listeningPort opens a throwaway TCP listener on an OS-assigned port, so the
// test depends on no external host and no hardcoded port that might be in use.
func listeningPort(t *testing.T) int {
	t.Helper()
	ln, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { ln.Close() })
	go func() {
		for {
			conn, err := ln.Accept()
			if err != nil {
				return // listener closed
			}
			conn.Close()
		}
	}()
	return ln.Addr().(*net.TCPAddr).Port
}

func TestScanPortsFindsTheOpenPort(t *testing.T) {
	t.Skip("ScanPorts is not implemented yet, see docs/TODO.md #NET-3")
	port := listeningPort(t)

	// Scan the open port plus its neighbour. Assert OpenPorts is EXACTLY the
	// one you opened: "the open port is in there somewhere" would pass for a
	// scanner that wrongly reports every port as open. (The neighbour is
	// almost always closed. If that ever flakes, that's worth understanding.)
	result, err := ScanPorts(context.Background(), "127.0.0.1", port, port+2)
	if err != nil {
		t.Fatal(err)
	}
	if !slices.Equal(result.OpenPorts, []int{port}) {
		t.Errorf("OpenPorts = %v, want exactly [%d]", result.OpenPorts, port)
	}
}
