package analyzer

// Scaffolded tests for ParseAnalysis, skipped until #AI-3 lands
// (docs/TODO.md).
//
// This is where the project meets the one input it cannot control. Your
// telemetry, prompt and schema are deterministic; the model's response is
// produced by something that can be wrong in new ways. So the tests worth
// writing are mostly the malformed cases, each with a different right answer:
//
//	empty response                   -> almost certainly an error
//	schema-shaped, empty causes      -> probably VALID: a healthy machine has no causes
//	schema-shaped, missing summary   -> ?
//	plain prose, schema not honoured -> ?
//
// The second one is the trap. A parser that treats "no causes" as malformed
// breaks the tool exactly when everything is fine.

import "testing"

const wellFormed = `{
  "summary": "Memory pressure with degraded network reachability.",
  "causes": ["hungry_process (pid 1234) holding ~9GB resident"],
  "fixes": ["Restart or investigate pid 1234", "Check the upstream link"],
  "severity": "high"
}`

func TestParseAnalysisWellFormed(t *testing.T) {
	t.Skip("ParseAnalysis is not implemented yet, see docs/TODO.md #AI-3")
	got, err := ParseAnalysis(wellFormed)
	if err != nil {
		t.Fatal(err)
	}
	if got.Summary == "" || got.Severity != "high" || len(got.Causes) != 1 || len(got.Fixes) != 2 {
		t.Errorf("got %+v", got)
	}
}

func TestParseAnalysisEmptyCausesIsValid(t *testing.T) {
	t.Skip("ParseAnalysis is not implemented yet, see docs/TODO.md #AI-3")
	// The trap above. Assert this parses with no error. netdiag.WriteReport
	// already skips the heading for an empty list, so the text report stays
	// clean too.
	_, err := ParseAnalysis(`{"summary": "All healthy.", "causes": [], "fixes": [], "severity": "low"}`)
	if err != nil {
		t.Errorf("a healthy machine's analysis was rejected: %v", err)
	}
}

func TestParseAnalysisEmptyResponseIsAnError(t *testing.T) {
	t.Skip("ParseAnalysis is not implemented yet, see docs/TODO.md #AI-3")
	// No partial result to salvage. Returning an Analysis with Summary ""
	// would put an empty section in the report as if the model said nothing
	// was wrong. If you defined your own error, assert it with errors.Is.
	if _, err := ParseAnalysis(""); err == nil {
		t.Error("want an error for an empty response")
	}
}

func TestParseAnalysisMissingSummaryIsDeliberate(t *testing.T) {
	t.Skip("ParseAnalysis is not implemented yet, see docs/TODO.md #AI-3")
	// parse.go's design question 2: json.Unmarshal will happily return
	// Summary "" here with no error. Error, or best-effort partial? Either is
	// defensible. Write the test for the one you chose, so the choice is
	// recorded somewhere other than your memory.
	t.Fatal("write me")
}

func TestParseAnalysisPlainProseFallback(t *testing.T) {
	t.Skip("ParseAnalysis is not implemented yet, see docs/TODO.md #AI-3")
	// The model ignored the schema and returned prose. Rare with
	// ResponseSchema, not impossible. Salvage it as {Summary: prose, Severity:
	// "unknown"}, or reject it? If you salvage and severity is an enum,
	// "unknown" must be in the enum: that's a schema change, not a parser
	// change.
	t.Fatal("write me")
}
