# Contributing

Keep the Python rules in `skills/promptfortify/scripts/scan_prompt.py` canonical. Add regression tests for new rules and known false positives. Do not add telemetry, network requests, remote-code execution, or automatic prompt execution to the scanner.

Run Python and JavaScript tests, regenerate the static site artifacts using `python tools/build.py`, and verify them using `python tools/build.py --check`. For changes to the skill, retain its review-before-execution boundary.

Use only synthetic or redacted example prompts. Do not submit secrets or sensitive real prompt data.
