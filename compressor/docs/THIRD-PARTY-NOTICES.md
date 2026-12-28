# Third-party software

Full license texts are in [../licenses](../licenses) and on https://promptfortify.com/licenses/. That page is built from `../licenses/components.json`.

The compressor was built from an original single-file page, kept unchanged as `../vendor/baseline.html`. Its libraries were extracted without changes, and `../vendor/vendor-lock.json` holds their fingerprints. On 2026-12-28 each one was compared with the package published on npm:

| Component | License | Compared with npm |
|---|---|---|
| brotli-wasm 3.0.0 or 3.0.1 | Apache-2.0 | WebAssembly file identical in both versions |
| tokenizers-wasm 1.0.0 | Apache-2.0 | WebAssembly file identical |
| @andersmyrmel/vard 1.2.1 | MIT | Code matches |
| DOMPurify 3.5.2 | Apache-2.0 or MPL-2.0 | Matches apart from what look like bundling differences |
| llm-moat 0.2.3 | MIT | Matches apart from what look like bundling differences |
| is-unsafe 2.0.4 | MIT | Matches apart from what look like bundling differences |
| @promptshield/core 1.0.1 | MIT | Not confirmed: the npm copy is minified |
| confusables 1.1.1 | MIT | Not confirmed: the npm copy is minified |

Not verified:

- The two WebAssembly files contain compiled Rust libraries. rust-brotli is credited; the smaller ones are not listed one by one.
- The original page says its token vocabulary was trained on 2,208 CC0 prompts from https://github.com/f/prompts.chat. That project's license does dedicate its prompts to the public domain under CC0 1.0, but the exact set of prompts used was not available to check.
