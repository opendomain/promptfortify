# PromptFortify Link Compressor — integration-ready v0.2.1

Build from the original supplied HTML with frozen token codec and embedded dependencies. Production destination: https://promptfortify.com/p/ (published from this repository by GitHub Pages).

## Start

- Open `../p/index.html` in a modern browser, or serve it via HTTPS/localhost. The same file is the standalone distribution. Secure-context Web Crypto is required for all new links; clipboard access and desktop deep links are browser/OS dependent.
- Enter or import a prompt. Review detected problems individually. Set the advisory link-length limit and optionally enter and confirm a strong password. Copy the resulting link or payload, or load the result in the current page. Opened links can be copied, exported, or loaded into the editor only after scanning and acknowledgment. Import preserves byte-exact UTF-8 line endings/BOM until edited; textarea editing follows browser newline normalization.
- To build from the unified repository root, run `python3 tools/build.py`; alternatively run `python3 compressor/build.py` to rebuild only the compressor using the existing shared rules. No dependency downloads are needed; the build verifies every extracted vendor hash. `extract.py` documents and reproduces extraction from the original attachment; do not run it to overwrite existing hashes unless intentionally auditing a baseline change. There is no build-time network dependency.
- Run `node tests/codecs.cjs` and `node tests/integrity.cjs`, and `node tests/providers.cjs` (Node 24 tested; browser-independent WebAssembly and Web Crypto checks). `python3 tests/smoke.py` uses Playwright and an installed Chromium binary (optionally set `CHROMIUM_PATH`, and `COMPRESSOR_URL` to test a deployed page). For browser use, test from HTTPS or localhost and file:// separately.

## Deploy manually, after review

The combined repository publishes its root; `p/index.html` serves `/p/`. Retain the homepage and download bundle alongside it. For GitHub Pages, publish a directory containing `p/index.html`; do not publish the entire source tree or baseline attachment (the root `_config.yml` excludes them). Do not replace existing project files without reviewing their integration. For hosts allowing headers, adapt `docs/hosting-headers.txt`. GitHub Pages does not offer arbitrary response header configuration via this file; its meta CSP covers runtime restrictions but not frame-ancestors. This package does not connect or publish to GitHub or Cloudflare.

## Features

- Immutable b1/t1 read support; newly generated b2, t2 and d1 checked with 128-bit truncated SHA-256, or e1 authenticated encrypted by AES-256-GCM. Selection compares actual candidate payload length (encrypted-envelope length when enabled). Parallel cancellable codec workers, 5-second candidate deadline. Advisory 4,000-character default, configurable. Never generate a legacy format as a new link.
- PBKDF2-HMAC-SHA256 (600,000 fixed iterations), random 16-byte salt and 12-byte nonce, 16-byte GCM tag. Password is separate from the link, no recovery. No persistence or telemetry in the new build. A link still exposes its length and could be captured by browser history, extensions, sync or recipients.
- Scanner also embeds the canonical PromptFortify browser rules and merges shared high-priority findings with the existing detector results. Scanner retains supplied DOMPurify, is-unsafe, vard, llm-moat, PromptShield and custom checks; opaque-origin sandbox, no network in CSP, distinct acknowledgment controls and fail-closed handling for scanner failures and budget. Scanner is separate from codec workers; a DOM-heavy pathological rule may monopolize the browser event loop, so a wall-clock scan timeout is best effort, not a hard guarantee. Scan policy limits input to 50,000 UTF-16 units; longer prompts cannot be released by this UI. Decoder cap remains 5 MB. A client-side UI cannot prevent a user manually copying visible text/address or using devtools.
- Claude Desktop prefill is documented, but the installed app and actual links were not tested. Claude web, ChatGPT, and Copilot receive URL-encoded text via `q`; Gemini receives the experimental `prompt` query parameter plus a clipboard fallback. No provider interaction is initiated automatically by this app. The provider may prefill, show a heading, ignore the parameter, or submit upon opening. Oversized links use explicit copy-and-open. Native provider behavior has not been live-tested.

## Release state

Implementation candidate, not production-certified. See `docs/TEST-REPORT.md`, `docs/LINK-FORMAT.md`, `docs/SECURITY.md`, `docs/THIRD-PARTY-NOTICES.md`, and `docs/MASTER-PROMPT.md` for the requested spec, validation evidence, limitations, and release gates. The provided vendor metadata is not an independently audited dependency manifest. Verify upstream notices and corpus licensing before redistributing publicly.
