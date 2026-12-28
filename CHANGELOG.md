# Changelog

## 0.3.0 — unified project (2026-12-27)

- Integrated Link Compressor v0.2.1 at `docs/p/index.html`; retained the five-mode portable v0.2.0 skill and all existing formats.
- Homepage now provides two prominent choices with existing navy/lime shield branding, plus the quick scanner and skill documentation.
- Compressor embeds the same generated rule pack used by the homepage and combines high findings with its existing guard; incomplete inspections fail closed.
- Single reproducible build/check step, shared-rule, codec, integrity, and provider tests, and updated GitHub Pages CI.
- Updated deployment, security/provider caveats and integration report. No publishing performed.

## 0.2.0 — 2026-12-27

- Retained SCAN, CLEAN, OPTIONS, RUN and FORTIFY. Direct natural-language FORTIFY activates the full workflow on compatible enabled hosts.
- Evidence-grounded OPTIONS research, prioritized defaults, measurable acceptance criteria, and post-execution verification.
- Expanded static rules for suspicious code execution, hidden markup, install hooks, tool configuration, credential access and approval bypass.
- Bounded Unicode normalization, Base64, hexadecimal, percent, HTML entity and Unicode-escape inspection; Python AST checks.
- Local ZIP, folder and multi-file scans with incomplete-coverage reporting, member limits and no extraction.
- Updated static website and downloadable portable skill; browser scanner remains text-only.
- Added regression tests and a Linux/Windows/macOS CI matrix.

Security limitations: heuristic results are not a guarantee; encoded inspection is bounded and one pass, some binaries/archives are skipped, and host tool capabilities determine research and verification coverage.
