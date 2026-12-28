# Changelog

## 0.6.0 — 2026-12-28

- The compressor can be installed as an app and works offline. After one visit, it opens, reloads, checks, compresses, protects and opens links without a connection. AI-service buttons still need one.
- An **Install app** button installs it in Chrome and Edge, and explains the steps in other browsers.
- Only the page itself is saved for offline use, never prompts or links. Online, the newest version always loads.
- The skill is unchanged.

## 0.5.3 — 2026-12-28

- Compressor: the ChatGPT, Gemini and Claude buttons now open longer prompts directly. The address can be up to 16,000 characters, up from 8,000, which fits nearly every 8,000-character prompt in English.
- Copilot stays at 8,000 because it rejects longer addresses. Its button copies longer prompts and opens Copilot, so they can be pasted.
- The skill is unchanged.

## 0.5.2 — 2026-12-28

- Compressor: links can now be up to 8,000 characters long before the length warning appears, up from 4,000. It is still only a warning, and you can change the number on the page.
- Compressor: opens in the light theme. Dark and System are still in the Theme menu. After Back or a reload, the page now always matches the theme shown in the menu.
- The skill is unchanged.

## 0.5.1 — 2026-12-28

- Added `plugin-claude/`, a text-only plugin for Anthropic's directory, which accepts scripts only from Verified organizations. It is the same skill without the Python scanners. `tools/build.py` generates it from `plugin/`.
- The website, the skill download and the OpenAI package are unchanged and keep the scanners.

## 0.5.0 — 2026-12-28

- Packaged the skill as a plugin, ready to submit to the Anthropic and OpenAI plugin directories. It now lives in `plugin/skills/promptfortify`, with a manifest for each. `tools/build.py` also writes `dist/promptfortify-plugin.zip`, the file to upload to OpenAI.
- The skill's scanners print a short summary that stays under 10,000 characters, because AI tools often cut longer output off. **Changed:** the full list of findings now needs `--full`. Exit codes are the same.
- The skill's header names its license and says when not to use it. Its tests moved out of the download.
- The website says how to start the skill in each tool. Codex and ChatGPT may not start it from a sentence alone.
- Added a privacy page.

## 0.4.1 — 2026-12-28

- Compressor: removed the "Share address" section. Links always use the address of the page itself, without any query string, or https://promptfortify.com/p/ from a local copy.

## 0.4.0 — 2026-12-28

Compressor

- Typed, imported and opened prompts now share one editable box. The separate "Opened prompt" panel, "Use in editor" and "Load here" are gone.
- The safety check runs on every prompt and every edit. Copy, save, share and AI-service buttons unlock only for the exact text that passed, and AI-service buttons now also work for typed prompts.
- New protected links need a password of at least 8 characters. Links made earlier with a shorter one still open.
- Unlocking a protected link keeps protection on, so an edited copy is not shared unprotected by accident.

Safety check, in the browser and the skill

- Fewer false alarms on everyday prompts, and more reworded attacks caught.
- Large encoded blocks are now decoded and checked. The skill's scanner used to skip blocks over 16,384 characters without saying so.
- Text with thousands of blank lines no longer slows the scanner down.
- `.env`, `.ssh` and `.aws` are now recognized after a space.
- Folder scans list `.git`, `node_modules`, `__pycache__` and media files as `excluded` instead of calling the scan incomplete. The new `--strict` option exits with 2 when anything was left out.

Website

- The homepage offers two choices, the compressor or the skill, with install steps for Claude, ChatGPT, Claude Code and Codex. The Quick Scan box and its JSON export are gone: the compressor runs the same check, and the skill's scanner still writes JSON.
- Added a licenses page, a "page not found" page, a site icon, link previews and a sitemap. The menu now shows on phones.
- The website moved from `docs/` to the repository root. `_config.yml` keeps source, tests and docs off it.

Project

- GitHub now runs the browser tests in Chromium, Firefox and WebKit on every push.
- One version number for the whole project. Docs rewritten, with all test information in `TESTING.md`.
- Fixed the built-file check on Windows.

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
