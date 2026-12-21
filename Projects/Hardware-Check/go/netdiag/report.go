package netdiag

// Writes a finished report (telemetry + Gemini analysis) to disk.
//
// Plumbing, not a learning exercise: generic "serialize to a timestamped
// file" logic with no project-specific concept in it.

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"strings"
	"time"
)

// WriteReport writes telemetry + analysis under data/reports/, timestamped,
// and returns the path so the CLI can say where it went.
//
// format: "json" (the full payload) or "text" (a short human-readable summary
// of the analysis only, not the raw telemetry). analysis may be nil (-no-ai).
func WriteReport(cfg Config, telemetry map[string]any, analysis *Analysis, format string) (string, error) {
	if err := cfg.EnsureDataDirs(); err != nil {
		return "", err
	}
	stamp := time.Now().Format("20060102_150405")

	switch format {
	case "json":
		data, err := json.MarshalIndent(map[string]any{"telemetry": telemetry, "analysis": analysis}, "", "  ")
		if err != nil {
			return "", err
		}
		path := filepath.Join(cfg.ReportsDir, "report_"+stamp+".json")
		return path, os.WriteFile(path, data, 0o644)

	case "text":
		var b strings.Builder
		fmt.Fprintf(&b, "Diagnostic report — %s\n\n", stamp)
		if analysis == nil {
			b.WriteString("(no Gemini analysis attached to this report)\n")
		} else {
			fmt.Fprintf(&b, "Summary: %s\nSeverity: %s\n", analysis.Summary, analysis.Severity)
			writeList(&b, "Likely cause(s):", analysis.Causes)
			writeList(&b, "Suggested fix(es):", analysis.Fixes)
		}
		path := filepath.Join(cfg.ReportsDir, "report_"+stamp+".txt")
		return path, os.WriteFile(path, []byte(b.String()), 0o644)
	}

	return "", fmt.Errorf("unknown report format %q (expected json or text)", format)
}

// writeList skips the heading entirely for an empty list: a healthy machine
// has no causes, and an empty bulleted section would look like a bug.
func writeList(b *strings.Builder, heading string, items []string) {
	if len(items) == 0 {
		return
	}
	fmt.Fprintf(b, "\n%s\n", heading)
	for _, item := range items {
		fmt.Fprintf(b, "  - %s\n", item)
	}
}
