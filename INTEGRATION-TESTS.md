# PromptFortify v0.3.0 — integration verification

## Source inputs

- PromptFortify skill project v0.2.0, including navy/lime brand, homepage, quick scanner, source rule definitions, package and CI.
- Link Compressor v0.2.1, including the existing frozen codec/dictionaries, source, provider adapters and format documentation.
- Updated compressor master prompt v2.2, with a unified-site integration addendum.

The five-mode skill's files and downloadable ZIP remain byte-for-byte unchanged from the input project. All legacy and modern format code/data and encryption framing remain unchanged. The site now ships one generated compressor at `p/index.html`, using the same canonical rule pack as the homepage plus the compressor's earlier Guard. Generated files rebuild with `python tools/build.py`.

## Local results (2026-12-27)

| Check | Result |
|---|---|
| Original Python skill tests | PASS — 22 |
| Original browser scanner tests | PASS — 12 |
| Shared rule merging and fail-closed tests | PASS — 6 |
| Codec round trips | PASS — 15, includes frozen t1 golden vector |
| Integrity, encryption and bomb-limit suite | PASS |
| Four provider URL encoding and length test suite | PASS |
| Generated skill ZIP matches original byte-for-byte | PASS |
| Site routes, relative navigation, CNAME and publish exclusions | PASS |
| Local HTTP requests for homepage, compressor, skill download and JS | PASS |
| Shared rule pack embedded in self-contained compressor | PASS |
| Reproducible generated artifacts check | PASS |
| Built application/worker/scanner syntax | PASS |

## Remaining release checks

Browser visual and sandbox/network tests were not run: the local Chromium launcher points to a missing executable. The browser acceptance suite is provided in `compressor/tests/smoke.py`, and manual navigation/preview instructions are in `DEPLOYMENT.md`. Provider links are constructed correctly but real provider prefill is unverified; Gemini is experimental and attempts clipboard copy on click. The scanner timeout is best-effort for DOM/regex work, not guaranteed preemption. Independent verification of the supplied third-party notices and training-data provenance remains required before public redistribution. No GitHub/Cloudflare account or DNS modifications made; the GitHub Pages settings must be configured by the repository owner.
