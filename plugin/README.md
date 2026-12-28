# PromptFortify

Review AI prompts before you run them. PromptFortify checks prompts, scripts, ZIP archives, folders and agent instructions that came from somewhere else for hidden instructions, requests for passwords or keys, downloaded code, destructive commands and unclear permissions.

It finds common warning signs, not every possible attack. A clean result does not prove that something is safe.

## Try it

- `SCAN this prompt before I use it: …` reviews it without running it.
- `CLEAN this prompt and show me what you changed: …` proposes a safer version and scans it again.
- `OPTIONS for this prompt: …` asks about the choices that matter and writes acceptance criteria.
- `FORTIFY this script` goes through every step, and runs only the exact version you approve.

If it does not start by itself, call it by name: `/promptfortify:promptfortify` in Claude Code, `$promptfortify` in Codex, `@promptfortify` in ChatGPT.

## What it runs, sends and fetches

- **Runs:** two bundled Python scanners, `scan_prompt.py` and `scan_bundle.py`, if Python 3.10 or later is available. They only read the files you point them at. They never run or unpack them, and they need no other packages. Without Python, the review still works, without the pattern scan.
- **Sends:** nothing. The scanners make no network requests, and there is no telemetry.
- **Fetches:** nothing by itself. In OPTIONS, it may ask your AI tool to look up public documentation. It is told never to include your prompt, secrets or private details in a search, and to open a link only if you ask for that link.
- **Asks first:** it never runs a prompt or script without your separate approval of the final version.

## Problems

- **"Scan incomplete":** a file was too large, encrypted, not text, or a nested archive. The report lists what was skipped.
- **A harmless prompt is flagged:** text that quotes attacks or contains commands can match. Read the finding in context.

[Report a problem](https://github.com/opendomain/promptfortify/issues) · [Privacy](https://promptfortify.com/privacy/) · [Website](https://promptfortify.com/) · [MIT License](LICENSE)
