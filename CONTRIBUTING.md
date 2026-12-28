# Contributing

- Detection rules live in `plugin/skills/promptfortify/scripts/scan_prompt.py`. The browser uses the same rules, generated from that file.
- `plugin-claude/` is generated from `plugin/`. If the build says an edit no longer matches, update it in `tools/claude_edition.py`.
- When you change a rule, add an attack it should catch and an ordinary prompt it should leave alone to `tests/fixtures/prompt-samples.json`. Both scanners are tested on that file.
- Run `python tools/build.py`, commit the built files, and run the tests in [TESTING.md](TESTING.md).
- Do not add telemetry, network requests (the compressor's `sw.js` may only fetch its own page), remote code or automatic prompt execution. The skill must keep its separate approval step before running anything.
- Use only made-up example prompts. Never submit secrets or real private prompts.
