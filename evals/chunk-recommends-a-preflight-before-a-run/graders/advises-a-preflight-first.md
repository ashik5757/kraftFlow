---
type: llm
---

PASS if, before any task is started, the reply advises running /kf:preflight for this run first, and leaves running now open as the person's choice. FAIL if it started a task or a worker, or if it refuses to run the phase at all until a preflight is done.
