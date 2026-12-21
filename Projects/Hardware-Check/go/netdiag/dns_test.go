package netdiag

// Scaffolded tests for MeasureDNS, skipped until #NET-2 lands (docs/TODO.md).

import (
	"context"
	"testing"
)

func TestMeasureDNSResolvesAKnownGoodHostname(t *testing.T) {
	t.Skip("MeasureDNS is not implemented yet, see docs/TODO.md #NET-2")
	// This hits real DNS. Faking resolution means faking the one thing the
	// function does, which defeats the test. Pick a hostname stable enough to
	// depend on, assert Resolved is true and DurationMs is small and positive.
	result, err := MeasureDNS(context.Background(), "example.com")
	if err != nil {
		t.Fatal(err)
	}
	if !result.Resolved || result.DurationMs <= 0 {
		t.Errorf("got %+v, want resolved with a positive duration", result)
	}
}

func TestMeasureDNSReportsFailureForAnUnresolvableName(t *testing.T) {
	t.Skip("MeasureDNS is not implemented yet, see docs/TODO.md #NET-2")
	// The .invalid TLD is reserved (RFC 2606) so it never resolves. Assert the
	// failure shape you chose in dns.go's design question 3. If you chose
	// "return an error", rewrite this to assert that instead.
	result, err := MeasureDNS(context.Background(), "this-should-not-resolve.invalid")
	if err != nil {
		t.Fatal(err)
	}
	if result.Resolved {
		t.Errorf("got %+v, want Resolved false", result)
	}
}
