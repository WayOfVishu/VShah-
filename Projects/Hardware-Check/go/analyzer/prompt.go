package analyzer

// Turns merged telemetry into a prompt Gemini can give a useful, structured
// answer to (project-charter.md Section 5.3).
//
// TODO (Phase 5, docs/TODO.md #AI-1). Secondary learning objective (Section 2:
// "structured prompting"). The requirement (5.3): "Build a structured prompt
// (define the schema you want back — don't let the model free-form it)."
//
// Two related design tasks, not one:
//  (a) The prompt text. What telemetry matters for Gemini to reason about,
//      and how you phrase the ask: a "you are a systems diagnostics
//      assistant" framing or not, the raw JSON verbatim or a summary first.
//  (b) The response schema: the shape you demand back. The SDK's
//      GenerateContentConfig takes a ResponseSchema (*genai.Schema) plus
//      ResponseMIMEType "application/json", and constrains the output to
//      match. That is the "don't let the model free-form it" mechanism. Read
//      the SDK's structured-output docs before designing this; don't hand-roll
//      prompt-based JSON coaxing when the SDK enforces it for you.
//
// Design questions:
//  1. Send the FULL merged telemetry, or trim/summarize it first? A bigger
//     prompt means more tokens, which matters even on a free tier limited by
//     request count (Section 9).
//  2. What is "rough severity" in the schema: a free string, or an enum
//     (genai.Schema has an Enum field)? An enum is easier for ParseAnalysis
//     and WriteReport downstream; a free string is easier for the model.
//  3. If a probe failed and its section is missing from the telemetry,
//     should the prompt say so, or just omit it and let Gemini not comment?

import (
	"fmt"

	"google.golang.org/genai"

	"hwcheck/go/netdiag"
)

// ResponseSchema is the shape demanded back from Gemini (point (b) above).
// nil until you define it: one property per netdiag.Analysis field. Keep it
// the single source of truth. cmd/hwcheck passes it to CallGemini, and
// prompt_test.go checks it against netdiag.Analysis.
var ResponseSchema *genai.Schema

// BuildPrompt builds the prompt text sent to Gemini from the merged telemetry.
func BuildPrompt(telemetry map[string]any) (string, error) {
	// Pseudocode:
	//   body, err := json.MarshalIndent(telemetry, "", "  ")   (or a trimmed summary, q1)
	//   if err: return "", err
	//   note any missing probe sections ("ping", "dns", "port_scan", "system") (q3)
	//   return a fixed instruction block (role, what to diagnose, keep it short)
	//       + the missing-section note + the telemetry JSON
	//
	// And ResponseSchema above (define it as a package-level value):
	//   &genai.Schema{Type: genai.TypeObject,
	//     Properties: one entry per netdiag.Analysis json field
	//       (summary: string, causes: array of string,
	//        fixes: array of string, severity: string with Enum, q2),
	//     Required: all of them}
	return "", fmt.Errorf("BuildPrompt: %w, see docs/TODO.md #AI-1", netdiag.ErrNotImplemented)
}
