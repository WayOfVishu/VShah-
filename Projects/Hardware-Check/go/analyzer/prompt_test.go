package analyzer

// Scaffolded tests for BuildPrompt and ResponseSchema, skipped until #AI-1
// lands (docs/TODO.md).
//
// Testing a prompt builder isn't like testing a probe. There is no correct
// output string: two prompts can be worded completely differently and both
// work, so comparing against a fixed string fails every time you improve the
// wording. Worth asserting instead:
//
//   - the telemetry that matters made it into the string at all
//   - a missing probe section doesn't produce a panic or the text "<nil>"
//   - whatever you decided about trimming (design question 1) actually happens
//
// The schema half is easier to test exactly, and more valuable:
// ResponseSchema is a real value with a fixed shape.

import (
	"strings"
	"testing"
)

// sickMachine is a small merged-telemetry map shaped like RunEngine plus
// netdiag.MergeTelemetry produce. Deliberately a sick machine: 91.4% CPU, 2.5%
// memory free, 40% packet loss, 1.5 s DNS.
func sickMachine() map[string]any {
	return map[string]any{
		"system": map[string]any{
			"cpu_model":        "Test CPU @ 3.00GHz",
			"cpu_core_count":   8,
			"cpu_load_percent": 91.4,
			"mem_total_kb":     16_000_000,
			"mem_available_kb": 400_000,
			"top_processes": []any{
				map[string]any{"pid": 1234, "name": "hungry_process", "resident_kb": 9_000_000},
			},
			"disk_total_kb":     500_000_000,
			"disk_available_kb": 2_000_000,
		},
		"memory_sandbox": []any{},
		"ping":           map[string]any{"host": "1.1.1.1", "avg_ms": 812.5, "packet_loss_percent": 40.0},
		"dns":            map[string]any{"hostname": "example.com", "duration_ms": 1500.0},
	}
}

func TestBuildPromptCarriesTheSignals(t *testing.T) {
	t.Skip("BuildPrompt is not implemented yet, see docs/TODO.md #AI-1")
	// If any of these numbers is missing, Gemini cannot comment on it, and the
	// vague analysis is your fault, not the model's. Assert on values, not
	// phrasing: "91.4" survives a rewrite of the sentence around it.
	prompt, err := BuildPrompt(sickMachine())
	if err != nil {
		t.Fatal(err)
	}
	for _, want := range []string{"91.4", "hungry_process", "812.5", "1500"} {
		if !strings.Contains(prompt, want) {
			t.Errorf("prompt is missing %q", want)
		}
	}
}

func TestBuildPromptSurvivesMissingProbeSections(t *testing.T) {
	t.Skip("BuildPrompt is not implemented yet, see docs/TODO.md #AI-1")
	// prompt.go's design question 3, as a test: a run where every probe failed.
	// Then decide the harder half on purpose: should the prompt SAY the probes
	// failed, or silently omit them? A model told "DNS timed out" may diagnose
	// the outage; a model shown nothing about DNS assumes it was fine. Assert
	// whichever you chose, with a comment saying why.
	telemetry := sickMachine()
	delete(telemetry, "ping")
	delete(telemetry, "dns")
	prompt, err := BuildPrompt(telemetry)
	if err != nil {
		t.Fatal(err)
	}
	if strings.Contains(prompt, "<nil>") {
		t.Errorf("prompt leaked a Go nil: %q", prompt)
	}
}

func TestResponseSchemaMatchesAnalysis(t *testing.T) {
	t.Skip("ResponseSchema is not defined yet, see docs/TODO.md #AI-1 point (b)")
	// Assert ResponseSchema.Properties has exactly the JSON tag names of
	// netdiag.Analysis's fields (reflect over the struct's `json` tags, so the
	// test can't drift from the struct), and that Required lists the ones you
	// decided are required. Today that contract is held together by comments
	// agreeing by hand; this is the cheapest place to catch the two sides
	// drifting apart. If severity is an enum, assert the allowed values too:
	// that's the assertion that one day catches "critical" when WriteReport
	// only knows low/medium/high.
	t.Fatal("write me")
}
