// Package netdiag is the Go side of hwcheck, minus the Gemini step: settings,
// the network probes, the runner for the C++ engine, the shared JSON contract
// and the report writer.
//
// config.go is plumbing, not a learning exercise. It gives every other file
// one obvious place to get settings from. Same pattern as
// Projects/League-ML/leagueml/config.py and Tools/Jira-Sync/jira_sync/config.py.
package netdiag

import (
	"bufio"
	"errors"
	"os"
	"path/filepath"
	"strings"
)

// ErrNotImplemented is what every docs/TODO.md stub returns, wrapped with its
// task ID, until you write it. cmd/hwcheck checks for it with errors.Is.
var ErrNotImplemented = errors.New("not implemented yet")

// Network probe defaults (project-charter.md Section 5.2). The port range is
// "configurable, user-supplied" per the spec; these are only what is used when
// the CLI caller doesn't pass -port-range. Stay above 1023 unless you have
// re-read Section 3's "no elevated privileges" boundary first.
const (
	DefaultPortStart = 1024 // inclusive
	DefaultPortEnd   = 1124 // exclusive
	PingCount        = 4    // ICMP echoes per latency check
)

// Config holds every setting. Build it once with LoadConfig and pass it down:
// no package-level globals, so a test can hand any function its own paths
// instead of patching shared state.
type Config struct {
	RepoRoot          string // Projects/Hardware-Check
	ReportsDir        string
	CacheDir          string // reserved for a Gemini response cache (#AI-2, design question 3)
	SysdiagEnginePath string // the compiled C++ binary
	GeminiAPIKey      string
	GeminiModel       string
}

// LoadConfig reads .env (if present) and the environment.
//
// hwcheck is run from Projects/Hardware-Check (`go run ./go/cmd/hwcheck`, or
// `./hwcheck` after `go build`), so the working directory is the repo root.
// Set HWCHECK_ROOT in the real environment to run it from anywhere else.
func LoadConfig() Config {
	root := envOr("HWCHECK_ROOT", ".")
	loadDotEnv(filepath.Join(root, ".env"))

	engine := envOr("SYSDIAG_ENGINE_PATH", "cpp/build/sysdiag_engine")
	if !filepath.IsAbs(engine) {
		engine = filepath.Join(root, engine)
	}

	return Config{
		RepoRoot:          root,
		ReportsDir:        filepath.Join(root, "data", "reports"),
		CacheDir:          filepath.Join(root, "data", "cache"),
		SysdiagEnginePath: engine,
		GeminiAPIKey:      os.Getenv("GEMINI_API_KEY"),
		GeminiModel:       envOr("GEMINI_MODEL", "gemini-flash-lite-latest"),
	}
}

// RequireGeminiKey returns the key, or a clear error if it is unset. Call it
// where a Gemini call is actually made, not at startup, so the network probes
// still work without a .env file.
func (c Config) RequireGeminiKey() (string, error) {
	if c.GeminiAPIKey == "" {
		return "", errors.New("GEMINI_API_KEY is not set. Copy .env.example to .env and fill in " +
			"a free key from https://aistudio.google.com/apikey")
	}
	return c.GeminiAPIKey, nil
}

// EnsureDataDirs creates data/reports and data/cache if missing. Idempotent.
func (c Config) EnsureDataDirs() error {
	for _, d := range []string{c.ReportsDir, c.CacheDir} {
		if err := os.MkdirAll(d, 0o755); err != nil {
			return err
		}
	}
	return nil
}

func envOr(key, fallback string) string {
	if v, ok := os.LookupEnv(key); ok && v != "" {
		return v
	}
	return fallback
}

// loadDotEnv copies KEY=value lines from path into the environment without
// overriding anything already set. A missing file is fine: .env only matters
// once you make a Gemini call.
//
// ponytail: handles only what .env.example uses (comments, blank lines,
// KEY=value). No quotes, no `export`, no multi-line values. Swap in
// github.com/joho/godotenv if you ever need those.
func loadDotEnv(path string) {
	f, err := os.Open(path)
	if err != nil {
		return
	}
	defer f.Close()

	sc := bufio.NewScanner(f)
	for sc.Scan() {
		line := strings.TrimSpace(sc.Text())
		if line == "" || strings.HasPrefix(line, "#") {
			continue
		}
		key, value, ok := strings.Cut(line, "=")
		if !ok {
			continue
		}
		key = strings.TrimSpace(key)
		if _, set := os.LookupEnv(key); !set {
			os.Setenv(key, strings.TrimSpace(value))
		}
	}
}
