package analyzer

// Turns Gemini's raw response into the netdiag.Analysis the rest of the app
// uses. Section 5.3: "Parse the response into: summary, likely cause(s),
// suggested fix(es), rough severity."
//
// TODO (Phase 5, docs/TODO.md #AI-3).
//
// If you used ResponseSchema (prompt.go), most of the parsing is
// json.Unmarshal into netdiag.Analysis. But "the model returned something
// that doesn't match the schema" is still a real failure, worth handling
// explicitly rather than assuming away.
//
// Design questions:
//  1. What does a malformed response look like in practice: empty text, a
//     schema-shaped object with empty causes/fixes, a missing summary, plain
//     prose because the model couldn't satisfy the schema? Which of those
//     return an error, and which return a best-effort partial result?
//  2. json.Unmarshal ignores unknown fields and leaves missing ones at their
//     zero value, so a response with no "summary" key parses without error
//     into Summary "". Is that what you want? (json.Decoder has
//     DisallowUnknownFields; there's no "require this field" option.)

import (
	"fmt"

	"hwcheck/go/netdiag"
)

// ParseAnalysis converts the raw response text into an Analysis.
func ParseAnalysis(raw string) (*netdiag.Analysis, error) {
	// Pseudocode:
	//   raw = strings.TrimSpace(raw); empty -> error
	//   var a netdiag.Analysis
	//   json.Unmarshal([]byte(raw), &a) fails -> error that quotes the first ~200 chars
	//   a.Summary == "" -> error, or keep a partial result (q1, your call)
	//   validate Severity against the enum you chose in prompt.go
	//   return &a, nil
	return nil, fmt.Errorf("ParseAnalysis: %w, see docs/TODO.md #AI-3", netdiag.ErrNotImplemented)
}
