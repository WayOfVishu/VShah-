// hwcheck is the CLI entry point (project-charter.md Section 5.4).
//
// Fully built (flag wiring, mechanical). Every function it calls that is still
// a docs/TODO.md stub returns netdiag.ErrNotImplemented. That's expected: this
// file gives you one place to run things from as each piece lands. Run it
// early and often; it tells you which TODO you're blocked on next.
//
// Usage, from Projects/Hardware-Check:
//
//	go run ./go/cmd/hwcheck                       # full pass: telemetry + Gemini analysis
//	go run ./go/cmd/hwcheck --raw                 # also print the raw telemetry JSON
//	go run ./go/cmd/hwcheck --no-ai               # skip the Gemini call (dev/rate-limit friendly)
//	go run ./go/cmd/hwcheck --export json         # write a report under data/reports/
//	go run ./go/cmd/hwcheck --memory-demo leak    # opt into one C++ memory-bug demo
//	go run ./go/cmd/hwcheck --ping-host 1.1.1.1 --dns-host example.com --port-range 1024:1124
//
// Or build once: `go build -o hwcheck ./go/cmd/hwcheck`, then `./hwcheck --raw`.
package main

import (
	"context"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"os"
	"slices"
	"strconv"
	"strings"

	"hwcheck/go/analyzer"
	"hwcheck/go/netdiag"
)

var memoryDemos = []string{"clean_cycle", "leak", "dangling_pointer", "double_free", "all"}

type options struct {
	raw, noAI         bool
	export            string
	memoryDemo        string
	pingHost, dnsHost string
	portStart         int
	portEnd           int
}

func main() {
	os.Exit(run(os.Args[1:]))
}

func run(args []string) int {
	opts, err := parseArgs(args)
	if errors.Is(err, flag.ErrHelp) {
		return 0
	}
	if err != nil {
		fmt.Fprintln(os.Stderr, "hwcheck:", err)
		return 2
	}

	if err := diagnose(context.Background(), netdiag.LoadConfig(), opts); err != nil {
		if errors.Is(err, netdiag.ErrNotImplemented) {
			fmt.Fprintln(os.Stderr, "Not implemented yet:", err)
		} else {
			fmt.Fprintln(os.Stderr, "hwcheck:", err)
		}
		return 1
	}
	return 0
}

func parseArgs(args []string) (options, error) {
	var o options
	fs := flag.NewFlagSet("hwcheck", flag.ContinueOnError)
	fs.BoolVar(&o.raw, "raw", false, "also print the raw merged telemetry JSON")
	fs.BoolVar(&o.noAI, "no-ai", false, "skip the Gemini analysis call")
	fs.StringVar(&o.export, "export", "", "write a report under data/reports/: json or text")
	fs.StringVar(&o.memoryDemo, "memory-demo", "", "run a C++ memory-sandbox demo: "+strings.Join(memoryDemos, ", "))
	fs.StringVar(&o.pingHost, "ping-host", "1.1.1.1", "host to measure ICMP latency against, and to port-scan")
	fs.StringVar(&o.dnsHost, "dns-host", "example.com", "hostname to time DNS resolution for")
	portRange := fs.String("port-range", "", fmt.Sprintf("START:END, END exclusive (default %d:%d)",
		netdiag.DefaultPortStart, netdiag.DefaultPortEnd))

	if err := fs.Parse(args); err != nil {
		return o, err
	}
	if o.export != "" && o.export != "json" && o.export != "text" {
		return o, fmt.Errorf("--export must be json or text, got %q", o.export)
	}
	if o.memoryDemo != "" && !slices.Contains(memoryDemos, o.memoryDemo) {
		return o, fmt.Errorf("--memory-demo must be one of %s, got %q", strings.Join(memoryDemos, ", "), o.memoryDemo)
	}
	var err error
	o.portStart, o.portEnd, err = parsePortRange(*portRange)
	return o, err
}

func parsePortRange(s string) (int, int, error) {
	if s == "" {
		return netdiag.DefaultPortStart, netdiag.DefaultPortEnd, nil
	}
	a, b, ok := strings.Cut(s, ":")
	start, errA := strconv.Atoi(a)
	end, errB := strconv.Atoi(b)
	if !ok || errA != nil || errB != nil || start < 1 || end > 65536 || start >= end {
		return 0, 0, fmt.Errorf("--port-range %q: want START:END with 1 <= START < END <= 65536", s)
	}
	return start, end, nil
}

func diagnose(ctx context.Context, cfg netdiag.Config, o options) error {
	engineReport, err := netdiag.RunEngine(ctx, cfg.SysdiagEnginePath, o.memoryDemo)
	if err != nil {
		return err
	}
	ping, err := netdiag.MeasurePing(ctx, o.pingHost, netdiag.PingCount)
	if err != nil {
		return err
	}
	dns, err := netdiag.MeasureDNS(ctx, o.dnsHost)
	if err != nil {
		return err
	}
	ports, err := netdiag.ScanPorts(ctx, o.pingHost, o.portStart, o.portEnd)
	if err != nil {
		return err
	}

	telemetry := netdiag.MergeTelemetry(engineReport, ping, dns, ports)
	if o.raw {
		out, err := json.MarshalIndent(telemetry, "", "  ")
		if err != nil {
			return err
		}
		fmt.Println(string(out))
	}

	var analysis *netdiag.Analysis
	if !o.noAI {
		prompt, err := analyzer.BuildPrompt(telemetry)
		if err != nil {
			return err
		}
		client, err := analyzer.NewClient(ctx, cfg)
		if err != nil {
			return err
		}
		raw, err := analyzer.CallGemini(ctx, client, cfg.GeminiModel, prompt, analyzer.ResponseSchema)
		if err != nil {
			return err
		}
		if analysis, err = analyzer.ParseAnalysis(raw); err != nil {
			return err
		}
		fmt.Printf("\nSummary: %s\nSeverity: %s\n", analysis.Summary, analysis.Severity)
	}

	if o.export != "" {
		path, err := netdiag.WriteReport(cfg, telemetry, analysis, o.export)
		if err != nil {
			return err
		}
		fmt.Printf("\nReport written to %s\n", path)
	}
	return nil
}
