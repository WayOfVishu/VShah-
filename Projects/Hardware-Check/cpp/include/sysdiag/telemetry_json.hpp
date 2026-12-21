#pragma once

// JSON serialization glue: SystemSnapshot / SandboxBugReport -> nlohmann::json
// -> stdout.
//
// Fully implemented (src/telemetry_json.cpp) — this is mechanical structural
// translation (struct field -> JSON key), not a C++ or systems concept worth
// spending your limited project time on. The field names declared here are
// the contract go/netdiag/schema.go (Go side) expects when it parses this
// binary's stdout — if you add fields to SystemSnapshot/SandboxBugReport
// later, update both sides together.

#include <nlohmann/json.hpp>

#include "sysdiag/memory_sandbox.hpp"
#include "sysdiag/system_info.hpp"

namespace sysdiag {

// nlohmann::json finds these via argument-dependent lookup (ADL) — this is
// the library's standard pattern for teaching it how to serialize a type you
// don't control (see nlohmann/json's README, "Arbitrary types conversions").
void to_json(nlohmann::json& j, const ProcessMemoryEntry& entry);
void to_json(nlohmann::json& j, const SystemSnapshot& snapshot);
void to_json(nlohmann::json& j, const SandboxBugReport& report);

// Combines a SystemSnapshot and however many sandbox demo reports were run
// into the single JSON object this binary prints to stdout. Top-level keys:
// "system" (SystemSnapshot) and "memory_sandbox" (array of SandboxBugReport)
// — matching go/netdiag/schema.go's SystemKey / MemorySandboxKey.
nlohmann::json build_report(const SystemSnapshot& snapshot,
                             const std::vector<SandboxBugReport>& sandbox_reports);

// Writes the JSON to stdout, one compact line, no trailing prose — hwcheck
// reads this stdout directly (see go/netdiag/engine.go), so
// nothing else should be printed to stdout by this binary.
void emit_report(const nlohmann::json& report);

}  // namespace sysdiag
