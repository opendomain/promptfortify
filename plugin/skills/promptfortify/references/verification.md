# Evidence and acceptance criteria

For OPTIONS and RUN, derive criteria from user requirements rather than generic quality promises. For each use an ID, measurable expected outcome and safe verification method. Example: C1: deliver one self-contained HTML file; inspect file inventory and offline dependencies. C2: keyboard controls move player; perform a bounded interactive test. C3: no unapproved network requests; inspect source and monitor authorized test runtime if available. Distinguish static evidence from runtime evidence.

After approval and execution, record actual verification:

| Criterion | Status | Evidence |
|---|---|---|
| C1 | PASS | One HTML artifact exists; source inspected. |
| C2 | NOT TESTED | Interactive environment unavailable. |
| C3 | FAIL | Unexpected outbound request observed. |

A failure is not a pass. Do not fabricate test output, research, source citations or checksums. Fix only inside approved scope; if the fix materially changes scope, request new approval. A static scan cannot prove software safe. Never execute an untrusted script as a verification shortcut. For subjective outcomes, use the user's rubric or present a reviewable sample and mark human review pending.
