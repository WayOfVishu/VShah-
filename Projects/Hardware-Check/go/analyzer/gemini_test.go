package analyzer

// Scaffolded tests for CallGemini, skipped until #AI-2 lands (docs/TODO.md).
//
// The rule this file exists to enforce: these tests NEVER call the real
// Gemini API. A suite that makes network calls is slow, fails offline, burns
// free-tier quota you need for real development, and becomes a suite you stop
// running.
//
// So everything here uses a fake. That is also why CallGemini is worth testing
// at all: #AI-2 isn't about Gemini, it's about retry and backoff logic, which
// is exactly the kind of code that looks right and is wrong. The interesting
// cases are all failures, and a fake produces failures on demand that you
// could barely trigger on purpose against the live API.
//
// The design question these tests can't answer for you (gemini.go, design
// question 4): CallGemini takes a *genai.Client, a concrete struct, so there's
// no way to hand it fakeGenerator below. The idiomatic Go answer is a small
// interface defined here, on the consumer side:
//
//	type generator interface {
//	    Generate(ctx context.Context, model, prompt string, schema *genai.Schema) (string, error)
//	}
//
// with a thin adapter that wraps the real client's Models.GenerateContent.
// Decide where the seam goes and change CallGemini's signature to match.

import (
	"context"
	"testing"

	"google.golang.org/genai"
)

// errFakeRateLimit stands in for whatever the SDK really returns on a 429.
// gemini.go's design question 1 asks what that is. Once you know, replace
// this with the real thing: leaving the placeholder would test your retry
// logic against an error the SDK never returns, which is worse than no test.
type errFakeRateLimit struct{}

func (errFakeRateLimit) Error() string { return "429 rate limited" }

// fakeGenerator fails the first failuresBeforeSuccess calls, then succeeds.
// It counts calls, because the count is what proves a retry happened.
type fakeGenerator struct {
	failuresBeforeSuccess int
	calls                 int
}

func (f *fakeGenerator) Generate(ctx context.Context, model, prompt string, schema *genai.Schema) (string, error) {
	f.calls++
	if f.calls <= f.failuresBeforeSuccess {
		return "", errFakeRateLimit{}
	}
	return `{"summary": "ok", "causes": [], "fixes": [], "severity": "low"}`, nil
}

func TestCallGeminiRetriesThenSucceeds(t *testing.T) {
	t.Skip("CallGemini is not implemented yet, see docs/TODO.md #AI-2")
	// A fake that fails twice then succeeds. Assert (a) CallGemini returns the
	// success response and (b) the fake was called exactly 3 times. Assert the
	// count, not only the return value: a loop that returns on the first
	// attempt would pass a return-value-only check against a fake that never
	// failed.
	t.Fatal("write me")
}

func TestCallGeminiGivesUpAfterTheAttemptLimit(t *testing.T) {
	t.Skip("CallGemini is not implemented yet, see docs/TODO.md #AI-2")
	// A fake that always fails. Assert CallGemini eventually returns an error
	// instead of retrying forever, after exactly the number of attempts you
	// chose. "Retries forever" is the most common bug in hand-written backoff,
	// and manual testing never shows it because you kill the process first.
	t.Fatal("write me")
}

func TestCallGeminiBackoffActuallyWaits(t *testing.T) {
	t.Skip("CallGemini is not implemented yet, see docs/TODO.md #AI-2")
	// Assert the delays grow (if you chose exponential), not merely exist.
	// A test that really sleeps 1s + 2s + 4s is a test nobody runs twice. Make
	// the delay schedule a function you can call directly, or inject the wait
	// (a func(time.Duration) field), then assert on recorded durations. If you
	// add jitter, assert bounds; if that feels awkward, it's a hint about how
	// the delay calculation is structured, not about the test.
	t.Fatal("write me")
}

func TestCallGeminiDoesNotRetryPermanentErrors(t *testing.T) {
	t.Skip("CallGemini is not implemented yet, see docs/TODO.md #AI-2")
	// The case that separates a real implementation from "retry on any error".
	// A 429 is transient; a 401 (bad key) or a malformed request fails the same
	// way every time, and retrying it five times only makes the user wait. Assert
	// a permanent error comes back immediately with calls == 1.
	t.Fatal("write me")
}

func TestCallGeminiCacheAvoidsASecondCall(t *testing.T) {
	t.Skip("caching is an open decision, see gemini.go design question 3")
	// Only if caching lives in CallGemini. Call twice with the same prompt,
	// assert the fake was hit once. If you decide caching belongs in
	// cmd/hwcheck instead, delete this test and say so in docs/TODO.md: a
	// skipped test for a decision already made against it is litter.
	t.Fatal("write me")
}
