# Testing

## Run the tests

```bash
python tools/build.py --check                                  # built files are up to date
python tools/test_site.py                                      # links, publishing rules, skill and plugin format, versions
python -m unittest discover -s tests                           # skill scanners, shared samples and install commands
npm test                                                       # browser scanner, link formats, encryption, AI-service links
```

The browser tests need Playwright:

```bash
pip install playwright==1.66.1
python -m playwright install chromium firefox webkit
python compressor/tests/smoke.py       # the compressor
python compressor/tests/offline.py     # offline use and installing
python tests/site_smoke.py             # homepage, licenses, privacy and 404 pages
```

| Setting | Effect |
|---|---|
| `BROWSER=firefox` or `webkit` | Use another browser. The default is `chromium` |
| `CHROMIUM_PATH=/path/to/chrome` | Use an installed Chrome instead of Playwright's |
| `COMPRESSOR_URL=https://promptfortify.com/p/` | Run `smoke.py` or `offline.py` against the live page |
| `SITE_LIVE=1` | Run `site_smoke.py` against the live site |

Name one or more cases to run only those, for example `python compressor/tests/smoke.py typed encrypted`. GitHub runs everything on every push: the first group on Linux, Windows and macOS, and the browser tests in Chromium, Firefox and WebKit.

## What the browser tests cover

- **Compressor:** light theme and 8,000-character link length by default, AI-service buttons for short and long prompts, one prompt box, editing opened prompts, locking and unlocking of buttons, password rules, protected links and older links, exact round trips, inert markup, over-long prompts, damaged links, reloads, everyday prompts and attacks. They also fail on page errors and network requests.
- **Offline:** opening the page, links and reloads with the server cut off, what is saved, updates, failing and stalled servers, the install button, and Chrome's own install check. Installing on a real phone has to be tried by hand.
- **Website:** both choices, the menu and page width on a desktop and a phone-size screen, copy buttons, and the licenses, privacy and "page not found" pages.

## Detection samples

`tests/fixtures/prompt-samples.json` holds everyday prompts that must not be blocked, and attacks that must be. Both scanners are tested on it.

These samples were used to tune the rules, so passing them says little about new prompts. To check that, 24 other everyday prompts and 12 other attacks were written before the last rule change. The skill's rules then raised no false alarm and caught 11 of the 12, compared with 1 false alarm and 8 caught before version 0.4.0. The missed attack was then fixed, so that set is now used up too. It is small, and written by the same author as the rules: treat it as a sanity check, not a detection rate.

## Skill and plugin format

`tools/test_site.py` checks the main rules offline. The official validators check more. With [Claude Code](https://code.claude.com/docs/en/setup) and the [skills-ref](https://github.com/agentskills/agentskills/tree/main/skills-ref) library installed:

```bash
claude plugin validate plugin
claude plugin validate --profile directory --strict plugin-claude
skills-ref validate plugin/skills/promptfortify
```

Both directories also run their own checks, which cannot be run from here. In particular, `claude plugin validate` does not check what Anthropic refuses from organizations that are not Verified. `tools/test_site.py` checks `plugin-claude/` against the rules that other publishers have reported.

## Not tested

- The skill running inside Claude, ChatGPT and Codex.
- Whether ChatGPT, Claude, Gemini and Copilot fill in the prompt when a link opens them. Only the web addresses are tested.
- Real phones, and Safari itself. WebKit is the engine Safari uses, not the same program.
- Screen readers.

## Link lengths

Characters in the link after `#`, for made-up samples:

| Prompt | UTF-8 bytes | b2 | t2 | d1 | Shortest |
|---|---:|---:|---:|---:|---|
| Plan three days in Lisbon. | 26 | 65 | 44 | 71 | t2 |
| Several languages, emoji, Windows line endings | 47 | 93 | 101 | 103 | b2 |
| One letter repeated | 12000 | 43 | 51 | 73 | b2 |
| Repeated JavaScript | 2560 | 81 | 136 | 107 | b2 |
| English with accents | 56 | 105 | 61 | 108 | t2 |

`https://promptfortify.com/p/#` adds 29 characters. Raw results are in `compressor/docs/benchmark-results.json`. Zstandard and LZMA were measured for size only and are not used; see `compressor/docs/extra-benchmark-results.json` and `compressor/tests/extra-benchmark.py`.

## Sources for the AI-service links

Checked 2026-12-27: [ChatGPT](https://searchgptforme.com/chatgpt/), [Claude](https://searchgptforme.com/claude/), [Copilot](https://searchgptforme.com/copilot/) and [more on Copilot](https://u2l.ai/tools/copilot-prompt-link-generator), [Gemini](https://discuss.ai.google.dev/t/opening-gemini-from-a-link-or-button-with-a-prompt-what-works-today/204335). Gemini has no confirmed way to fill in a prompt from a link, so the app also copies it. Claude Desktop's link format is [documented by Anthropic](https://support.claude.com/en/articles/14729294-open-claude-desktop-with-a-link).
