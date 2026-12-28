# Prompt compressor

Source of https://promptfortify.com/p/. The build produces one self-contained file, `../p/index.html`, that loads nothing from other sites and also works from a local copy. `sw.js` and `app.webmanifest` next to it make the website installable and keep it working offline.

## Build and test

From the repository root, run `python tools/build.py`. It checks the fingerprint of every frozen file in `vendor/` and downloads nothing. Tests are described in [TESTING.md](../TESTING.md).

`extract.py` documents how `vendor/` was extracted from the original `vendor/baseline.html`. Only run it to audit that step.

## How it behaves

- **One prompt box.** Typed, imported and opened prompts share it. Every prompt and every edit is checked, and copying, saving, sharing and AI-service buttons stay locked until the check passes or each problem is acknowledged.
- **Exact round trips.** Imported and opened text keeps its line endings and byte-order mark until it is edited.
- **Shortest link wins.** Three compressors (`b2`, `t2`, `d1`) run in parallel for up to 5 seconds. Older `b1` and `t1` links still open but are never created. See [LINK-FORMAT.md](docs/LINK-FORMAT.md).
- **Optional password.** AES-256-GCM with a key from PBKDF2 (600,000 rounds). New links need at least 8 characters. A lost password cannot be recovered.
- **Limits.** Prompts over 50,000 characters cannot be checked, so they stay locked. Links that decode to more than 5 MB are rejected. The 8,000-character link length is only a warning, and the page lets you change it.
- **AI services.** ChatGPT, Claude and Copilot receive the prompt in the web address. Gemini support is experimental, so the prompt is also copied to the clipboard. A service may ignore the text or submit it right away. Addresses can be up to 16,000 characters (8,000 for Copilot, which rejects longer ones); past that, the button copies the prompt and opens the service instead.
- **Offline copy.** `sw.js` saves the page itself and nothing else, never prompts, links or addresses with a query. Online, the newest page always wins; the copy is used without a connection, when the server fails, or when it does not answer within 4 seconds.

## Layout

| Path | Contents |
|---|---|
| `src/` | Page, styles, app, link formats, AI-service links, scanner, and the offline and install files. `rules.mjs` is built from the skill's rules |
| `vendor/` | Frozen third-party code and token data, with fingerprints in `vendor-lock.json` |
| `licenses/` | License texts, used to build the licenses page |
| `docs/` | Link format, security notes, third-party details, original specification and sample response headers |
| `tests/` | Codec, integrity, AI-service link, browser and offline tests |

[docs/SECURITY.md](docs/SECURITY.md) covers what the safety check can and cannot do. [docs/THIRD-PARTY-NOTICES.md](docs/THIRD-PARTY-NOTICES.md) covers where the third-party code came from.
