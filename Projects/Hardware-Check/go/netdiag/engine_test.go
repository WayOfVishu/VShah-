package netdiag

// Scaffolded tests for RunEngine, skipped until #NET-4 lands (docs/TODO.md).
// They don't run the real C++ binary (that's an integration concern, not a
// unit test). They point RunEngine at a tiny shell script that follows
// sysdiag_engine's contract, so you can test success and failure handling
// before cpp/build/sysdiag_engine exists or works. Runs on Linux/WSL2.

import (
	"context"
	"os"
	"path/filepath"
	"reflect"
	"testing"
)

// fakeEngine writes an executable /bin/sh script and returns its path.
func fakeEngine(t *testing.T, body string) string {
	t.Helper()
	path := filepath.Join(t.TempDir(), "fake_engine")
	if err := os.WriteFile(path, []byte("#!/bin/sh\n"+body+"\n"), 0o755); err != nil {
		t.Fatal(err)
	}
	return path
}

func TestRunEngineReturnsParsedJSONOnSuccess(t *testing.T) {
	t.Skip("RunEngine is not implemented yet, see docs/TODO.md #NET-4")
	path := fakeEngine(t, `printf '%s\n' '{"system": {}, "memory_sandbox": []}'`)

	got, err := RunEngine(context.Background(), path, "")
	if err != nil {
		t.Fatal(err)
	}
	want := map[string]any{"system": map[string]any{}, "memory_sandbox": []any{}}
	if !reflect.DeepEqual(got, want) {
		t.Errorf("got %#v, want %#v", got, want)
	}
}

func TestRunEngineMissingBinaryIsAClearError(t *testing.T) {
	t.Skip("RunEngine is not implemented yet, see docs/TODO.md #NET-4")
	// Assert the error you chose in engine.go's design question 2 (errors.Is
	// against your sentinel, or errors.As against your type), not just
	// "some error came back".
	_, err := RunEngine(context.Background(), filepath.Join(t.TempDir(), "does_not_exist"), "")
	if err == nil {
		t.Fatal("want an error for a missing binary")
	}
}

func TestRunEngineNonZeroExitSurfacesStderr(t *testing.T) {
	t.Skip("RunEngine is not implemented yet, see docs/TODO.md #NET-4")
	// main.cpp prints "sysdiag_engine error: ..." to stderr and exits 1 while
	// #SYS-1 is a stub. Assert that text reaches the caller's error, because
	// that line is how the person running hwcheck learns which TODO blocks them.
	path := fakeEngine(t, `echo 'sysdiag_engine error: boom' >&2; exit 1`)
	_, err := RunEngine(context.Background(), path, "")
	if err == nil {
		t.Fatal("want an error for a non-zero exit")
	}
	t.Fatal("write me: assert err mentions the stderr text")
}
