# PromptFortify

Review AI prompts before you use them. PromptFortify guides Claude through checking prompts, scripts, folders and agent instructions that came from somewhere else. It looks for hidden instructions, requests for private data, destructive steps, code from unknown places and unclear permissions.

It finds common warning signs, not every possible attack. A clean result does not prove that something is safe.

## Try it

- "SCAN this prompt before I use it: …" reviews it without running it.
- "CLEAN this prompt and show me what you changed: …" proposes a safer version and reviews it again.
- "OPTIONS for this prompt: …" asks about the choices that matter and writes acceptance criteria.
- "FORTIFY this script" goes through every step, and runs only the exact version you approve.

If it does not start by itself, ask for it by name: "Use PromptFortify to review this prompt."

## What it runs, sends and fetches

- **Runs:** the plugin contains only text and one icon. It has no scripts, hooks or servers. In apps where Claude can run code, Claude may write a short check of its own to look for hidden characters. It treats the prompt as data during that check.
- **Sends:** nothing to PromptFortify. There is no telemetry.
- **Fetches:** nothing by itself. In OPTIONS, Claude may look up public documentation. It is told never to include your prompt or private details in a search, and to open a link only if you ask for that link.
- **Saves:** Claude may put the prompt in a temporary file to check it, and is told to delete that file afterwards.
- **Asks first:** it never runs a prompt or script without your separate approval of the final version.

## Limits

- This version has no automatic pattern scanner. The full version adds one, along with ZIP archive checks. See the [website](https://promptfortify.com/).
- Archives and other files that are not text are reported as not reviewed.
- A harmless prompt can be flagged when it quotes an attack. Read each finding in context.

[Report a problem](https://github.com/opendomain/promptfortify/issues) · [Privacy](https://promptfortify.com/privacy/) · [MIT License](LICENSE)
