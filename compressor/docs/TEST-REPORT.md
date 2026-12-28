# Test and benchmark report

Status: implementation candidate. Browser acceptance remains incomplete.

## Executed tests

- Reproducible build: vendor SHA-256 lock verified; one self-contained HTML produced. Original source kept unchanged. All added JavaScript source syntax checks passed.
- `node tests/codecs.cjs`: 15 verified modern-codec round trips, 5 samples × 3 codecs. Source corpus is synthetic (short English, BOM/CRLF and multilingual emoji, 12k repetitive text, repeated JavaScript, accented English). Original token fixture exact; b1/t1 legacy decode from generated baseline-format fixture; modern digest mutation rejected; encryption/authentication and wrong-password/tamper tests for each algorithm; exact encrypted length check. Node v24.24.0 runtime. Timing is serial warm/mixed cold, includes encode+decode, not full browser UI latency. Not a representative broad corpus, memory profiling or proof of 5-second browser UI behavior. See `benchmark-results.json`.
- `node tests/integrity.cjs`: independent Node crypto AES-GCM decrypt of Web Crypto result, random salt/IV, Brotli trailing data rejection, compressed >5 MB expansion rejection for Brotli and Deflate, empty payload codec round trips, malformed/unknown/oversize rejection. Passed.

## Observed candidate lengths

| Synthetic prompt | UTF-8 bytes | b2 | t2 | d1 | Winner |
|---|---:|---:|---:|---:|---|
| Plan three days in Lisbon. | 26 | 65 | 44 | 71 | t2 |
| BOM/CRLF multilingual | 47 | 93 | 101 | 103 | b2 |
| Repetitive As | 12000 | 43 | 51 | 73 | b2 |
| Repeated JavaScript | 2560 | 81 | 136 | 107 | b2 |
| Accented natural language | 56 | 105 | 61 | 108 | t2 |

Fragment lengths alone; add 28 characters for `https://promptfortify.com/p/` and one `#` (29 total). Exact compressed length may vary when platform-native Deflate implementations choose different valid encodings; decoding must remain interoperable. On this small sample, token wins 2/5, Brotli 3/5. Deflate retained as broadly implementable, not demonstrated compression winner. Native Zstandard (level 19, Node zlib) and LZMA-Alone (preset 9, Python) size-only comparisons were also performed using theoretical modern-envelope overhead; see `extra-benchmark-results.json` and `tests/extra-benchmark.py`. They are not browser implementations, so neither is shipped or assigned a public format. No extra licensed browser artifacts were supplied and network installation was not used. Full evaluation and dictionary training are release follow-ups.

## Browser tests, 2026-12-27

`tests/smoke.py` passes in desktop Chrome on Windows: 10 independent cases covering the single prompt box, editing opened prompts, approval withdrawal on edit, acknowledgment gating, encrypted links and retained protection, exact round trips, inert markup, legacy links, over-long prompts, damaged links, link switching and reload. No page errors and no network requests. Other browsers, assistive technology and live provider handoffs remain untested. This supersedes the section below for the cases listed.

## Browser test blocked (earlier environment)

Playwright's `/usr/bin/chromium` launcher points to a missing executable (`/usr/lib/chromium/chromium`). No local runnable Chromium, Firefox or Safari browser was found. `tests/smoke.py` is provided for execution on an installed browser; results for DOMPurify, scanner iframe operation, CSP and network isolation, acknowledgment gating, preview and race behavior, clipboard, advisory thresholds, visual/accessibility, mobile and cross-browser links are NOT verified. Do not call this production-ready. Scanner browser support and hard preemption remain release concerns. No live provider handoffs performed.

Claude Desktop's exact `claude://claude.ai/new?q=` format and approximately 14,000-character decoded prompt cap were confirmed in official documentation: https://support.claude.com/en/articles/14729294-open-claude-desktop-with-a-link (checked 2026-12-27). Claude web prefill was not verified and remains copy-and-open. Other providers use fixed new-site destinations, no query guesses. Sources: https://help.openai.com/en/articles/12677804-what-is-chatgpt-faq ; https://support.google.com/gemini/answer/14886647 ; https://support.microsoft.com/en-us/microsoft-365-copilot/get-started-writing-prompts-in-microsoft-365-copilot .

## v0.2.1 provider link update

`node tests/providers.cjs` passed: exact URL encoding for all four providers including CRLF, Unicode, emoji, delimiters and literal percent signs; query injection resistance; encoded 8,000-character boundary and oversize behavior; invalid Unicode rejection. Browser/provider end-to-end behavior remains unverified. The four direct templates are ChatGPT `https://chatgpt.com/?q=`, Gemini `https://gemini.google.com/app?prompt=` (experimental plus clipboard fallback), Copilot `https://copilot.microsoft.com/?q=`, Claude `https://claude.ai/new?q=`. The app does not auto-submit. Site behavior is provider-controlled; Copilot in particular may submit on open. Earlier v0.2.0 copy-only decisions above are superseded by this owner-requested amendment.

Evidence checked 2026-12-27: https://searchgptforme.com/chatgpt/ ; https://searchgptforme.com/claude/ ; https://searchgptforme.com/copilot/ ; https://discuss.ai.google.dev/t/opening-gemini-from-a-link-or-button-with-a-prompt-what-works-today/204335 ; https://chromewebstore.google.com/detail/gemini-url-prompt/kdbgjkfdooaiompgeckjbegnnccchmma ; https://u2l.ai/tools/copilot-prompt-link-generator . The Gemini URL is not verified to work natively; cited browser extension supports that parameter but is not installed or required by this project.
