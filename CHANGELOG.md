# Changelog

## Unreleased

- Compressor: typed, imported and opened prompts now share one editable box. Opened prompts can be edited directly, so the separate "Opened prompt" panel, "Use in editor" and "Load here" are gone.
- Compressor: the safety check runs on every prompt and every edit; copy, save, share and AI-service buttons unlock only for the exact text that passed. AI-service buttons are now also available for typed prompts.
- Compressor: unlocking a password-protected link keeps protection on, so an edited copy is not shared unprotected by accident.
- Moved the website from `docs/` to the repository root, where GitHub Pages publishes from, so promptfortify.com serves the homepage instead of the README.
- Added `_config.yml` to keep source, tests and repository docs off the website.
- Homepage choices now read "Use the prompt compressor" and "Install the AI skill", with a direct link to the install guide.
- Fixed the generated-artifact check on Windows: stable ZIP entry order, and ZIP contents compared instead of compressed bytes.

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
