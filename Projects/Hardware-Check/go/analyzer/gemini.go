// Package analyzer turns merged telemetry into a Gemini analysis:
// prompt.go builds the prompt and the response schema, gemini.go calls the
// API, parse.go turns the response into a netdiag.Analysis.
package analyzer

import (
	"context"
	"fmt"

	"google.golang.org/genai"

	"hwcheck/go/netdiag"
)

// NewClient constructs a Gemini API client. Built for you: reading a key and
// constructing the SDK client isn't a concept worth your time. Fails if
// GEMINI_API_KEY is unset. That check happens here, when a call is actually
// about to be made, so -no-ai runs work without a .env file.
func NewClient(ctx context.Context, cfg netdiag.Config) (*genai.Client, error) {
	key, err := cfg.RequireGeminiKey()
	if err != nil {
		return nil, err
	}
	return genai.NewClient(ctx, &genai.ClientConfig{APIKey: key, Backend: genai.BackendGeminiAPI})
}

// ============================================================================
// TODO (Phase 5, docs/TODO.md #AI-2). Secondary learning objective
// (project-charter.md Section 2: "talking to a real external API with rate
// limits, error handling"). Requirement 5.3: "Handle rate limits and API
// errors gracefully (this will happen on the free tier)."
//
// You WILL hit HTTP 429 (rate limited) during real testing on the free tier;
// Section 9 puts it at roughly 5-15 requests/minute. That isn't a "just in
// case" path, it's a normal, reproducible condition during development.
//
// Design questions:
//  1. What does the google.golang.org/genai SDK return on a 429: a distinct
//     error type you can match with errors.As, or something you have to dig a
//     status code out of? Read the package's error types before assuming.
//  2. Retry with backoff: fixed delay or exponential? How many attempts before
//     giving up? Use time.After in a select on ctx.Done() rather than
//     time.Sleep, so a cancelled ctx stops the wait. (Same design problem in a
//     different API: Projects/League-ML/leagueml/ingestion/riot_client.py's
//     #ING-2 TODO.)
//  3. Section 10 says to cache responses during development so you aren't
//     re-calling the API on every run. Does that cache live in this function,
//     or does cmd/hwcheck decide before ever calling it? (cfg.CacheDir exists
//     for this.)
//  4. Testing: *genai.Client is a concrete struct, so a test can't swap in a
//     fake for it. gemini_test.go explains the seam you'll probably want: a
//     small interface this function accepts instead. Changing this signature
//     (and the one call in cmd/hwcheck/main.go) is allowed.
// ============================================================================

// CallGemini sends prompt to model, constrained to schema, and returns the
// raw response text for ParseAnalysis. Its job is "get a response back,
// retrying sanely on transient failures", not parsing.
func CallGemini(ctx context.Context, client *genai.Client, model, prompt string, schema *genai.Schema) (string, error) {
	// Pseudocode:
	//   cfg := &genai.GenerateContentConfig{ResponseMIMEType: "application/json",
	//                                       ResponseSchema: schema}
	//   for attempt := 0; attempt < maxAttempts; attempt++:
	//       resp, err := client.Models.GenerateContent(ctx, model, genai.Text(prompt), cfg)
	//       success -> return resp.Text(), nil
	//       transient (429 / 5xx in the error) -> sleep base * 2^attempt (+ jitter),
	//           respecting ctx.Done()
	//       anything else (bad key, unknown model) -> return the error straight away
	//   out of attempts -> return the last error, wrapped with context
	return "", fmt.Errorf("CallGemini: %w, see docs/TODO.md #AI-2", netdiag.ErrNotImplemented)
}
