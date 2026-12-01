Pending acceptance work after this allocating-store batch:

- Finish all three original/parent/current Octane comparisons. Keep original
  68a1166 accepted; do not dismiss material per-case regressions as noise.
- V8 interpreter-assembler.cc:822 reads Register::feedback_vector directly;
  bytecode-register.h:245 maps that register to a frame slot. Our frame_feedback
  still loads state.b then b.feedback, two dependent reads. A typed frame slot
  is a candidate for the remaining hot-probe cost, with call-entry/memory cost
  measured explicitly. Existing jump_offset/cursor_delta are live control APIs;
  do not silently repurpose them or volatile owner scratch cells. No JS FP/GPR
  reservation needed. Lazy feedback creation must update the live frame slot.
- Disabled feedback currently still permits a cold observation allocation which
  will not publish a handler. Avoid this unnecessary optional work in a later
  properly rebuilt/tested batch; it is not a correctness/performance-acceptance
  shortcut for normal measured runs.
- Allocation helper defensively repeats guards already proven in IR. Any attempt
  to narrow its contract must preserve exact IDs, metadata lifetime and failure
  owner behavior and must be measured independently, not assumed profitable.

Potentially better than growing JSAsmState: the existing constant-pool register
is x27. Compiler/reader place cpool immediately after a variable-size bytecode
header (debug or stripped); zero-count pools currently leave cpool NULL.
Move the canonical feedback word from the fixed header into an explicit 8-byte
constant-pool prefix and always initialize cpool, even when empty. Removing the
old word and adding the prefix keeps total allocation and every existing
nonempty cpool address unchanged in both header forms. A closed typed load at
x27 minus 8 could replace state.b -> b.feedback with ONE ordinary IR load,
without adding registers, growing frames or maintaining duplicate pointers.
All C metadata access must go through the canonical prefix accessor. Account
and test prefix bytes, zero pools, debug/stripped compiler/reader allocations,
ROM, lazy/disabled feedback, serialization/reset, recursion and mixed C/JS.
Add exact readonly x27 permission for property feedback only; no general negative
constant-pool capability. This is an architectural data-layout optimization, not
manual code-address tuning. Do not build while the frozen Octane run is active.
