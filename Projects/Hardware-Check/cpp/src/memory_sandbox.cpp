#include "sysdiag/memory_sandbox.hpp"

#include <stdexcept>

// TODO (Phase 1, weeks 3-4 — docs/TODO.md #MEM-1)
// See the design questions and constraints in
// include/sysdiag/memory_sandbox.hpp above the class declaration — read
// those before writing any code here. This file is intentionally left with
// nothing but stubs: no member layout, no helper functions, no partial
// implementation to react to. That's not an oversight.
//
// One implementation note, not a design question — a plain fact you need
// regardless of how you design the rest: `delete` on a raw pointer does
// NOT set that pointer to nullptr. It stays pointing at memory that's now
// unowned. That's what makes demo_dangling_pointer and demo_double_free
// possible to write at all — the pointer variable itself doesn't know
// anything happened.

namespace sysdiag {

SandboxBugReport MemorySandbox::demo_clean_cycle() {
    // Pseudocode:
    //   int* p = new int[N]; fill it; read it back; delete[] p;
    //   return {"clean_cycle", true, "allocate, use, free -- ASan and Valgrind both silent"};
    throw std::logic_error("demo_clean_cycle() is not implemented yet — see docs/TODO.md #MEM-1");
}

SandboxBugReport MemorySandbox::demo_leak() {
    // Pseudocode:
    //   new int[N], use it, and simply never delete it (let the pointer go out of scope)
    //   return {"leak", true, "<what valgrind --leak-check=full reported: definitely lost N bytes>"};
    throw std::logic_error("demo_leak() is not implemented yet — see docs/TODO.md #MEM-1");
}

SandboxBugReport MemorySandbox::demo_dangling_pointer() {
    // Pseudocode:
    //   store a new int in the private member you declared (header q3)
    //   delete it -- the member still holds the old address
    //   read through it (use-after-free: undefined behaviour, q1)
    //   return {"dangling_pointer", <true if you got here>, "<ASan's heap-use-after-free report>"};
    throw std::logic_error(
        "demo_dangling_pointer() is not implemented yet — see docs/TODO.md #MEM-1");
}

SandboxBugReport MemorySandbox::demo_double_free() {
    // Pseudocode:
    //   int* p = new int; delete p; delete p;   (undefined behaviour, q1)
    //   the process may abort before this returns -- ran_to_completion may never
    //   be written (header q4); say so in a comment
    //   return {"double_free", true, "<what glibc / ASan printed>"};
    throw std::logic_error("demo_double_free() is not implemented yet — see docs/TODO.md #MEM-1");
}

std::vector<SandboxBugReport> MemorySandbox::run_all() {
    // Pseudocode:
    //   return {demo_clean_cycle(), demo_leak(), demo_dangling_pointer(), demo_double_free()};
    //   only reached through an explicit --memory-demo=all flag in main.cpp (header q2)
    throw std::logic_error("run_all() is not implemented yet — see docs/TODO.md #MEM-1");
}

}  // namespace sysdiag
