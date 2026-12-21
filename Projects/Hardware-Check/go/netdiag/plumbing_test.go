package netdiag

// Real, running tests for the built plumbing (config.go, schema.go). Unlike
// the probe tests, nothing here is skipped: this code is finished.

import (
	"os"
	"path/filepath"
	"testing"
)

func TestLoadDotEnvSkipsCommentsAndNeverOverrides(t *testing.T) {
	path := filepath.Join(t.TempDir(), ".env")
	body := "# comment\n\nHWCHECK_TEST_NEW = from-file\nHWCHECK_TEST_SET=from-file\nnot a pair\n"
	if err := os.WriteFile(path, []byte(body), 0o644); err != nil {
		t.Fatal(err)
	}
	t.Setenv("HWCHECK_TEST_SET", "from-env")
	t.Setenv("HWCHECK_TEST_NEW", "")
	os.Unsetenv("HWCHECK_TEST_NEW") // t.Setenv restores it after the test

	loadDotEnv(path)

	if got := os.Getenv("HWCHECK_TEST_NEW"); got != "from-file" {
		t.Errorf("HWCHECK_TEST_NEW = %q, want %q", got, "from-file")
	}
	if got := os.Getenv("HWCHECK_TEST_SET"); got != "from-env" {
		t.Errorf("HWCHECK_TEST_SET = %q, want the real env to win", got)
	}
}

func TestMergeTelemetryOmitsNilProbesAndCopies(t *testing.T) {
	engine := map[string]any{SystemKey: map[string]any{}, MemorySandboxKey: []any{}}
	ping := &PingResult{Host: "1.1.1.1", Reachable: true}

	merged := MergeTelemetry(engine, ping, nil, nil)

	if merged[PingKey] != ping {
		t.Errorf("ping section missing")
	}
	for _, key := range []string{DNSKey, PortScanKey} {
		if _, present := merged[key]; present {
			t.Errorf("nil probe %q should be omitted, not null", key)
		}
	}
	if _, mutated := engine[PingKey]; mutated {
		t.Errorf("MergeTelemetry mutated the caller's engine report")
	}
}
