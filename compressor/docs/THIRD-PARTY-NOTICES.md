# Vendor provenance and licensing

The precise versions are those declared by the supplied original HTML, not independently recovered upstream package lockfiles. `vendor/vendor-lock.json` fingerprints every extracted source and compressed frozen data object plus the complete baseline. Upstream logic is kept in the original bundled form; new wrappers/format codecs do not alter the frozen token algorithm. `extract.py` is a reproducible audit extraction. The original HTML is included unmodified for comparison only. The new distribution excludes its Google Fonts and host snapshot/restore script.

| Component | Version stated in baseline | License stated in baseline |
|---|---|---|
| brotli-wasm | 3.x (exact patch unknown) | Apache-2.0 |
| Hugging Face tokenizers-wasm | 1.0.0 | Apache-2.0 |
| DOMPurify | 3.5.2 | Apache-2.0 or MPL-2.0 |
| vard | 1.2.1 | MIT |
| llm-moat | 0.2.3 | MIT |
| @promptshield/core | 1.0.1 | MIT |
| is-unsafe | 2.0.4 | MIT |
| confusables | 1.1.1 | MIT |

Origin references: https://github.com/httptoolkit/brotli-wasm ; https://github.com/huggingface/tokenizers ; https://github.com/cure53/DOMPurify ; package annotations embedded in the baseline JS. The baseline states that frozen vocabulary/table were trained on 2,208 CC0 prompts from https://github.com/f/prompts.chat . The training snapshot, actual data license and full upstream notices were not independently verified and should be verified before public distribution. This project does not retrain any model or fetch the corpus. SHA-256 locks identify exact provided artifacts; they are not proof of upstream package integrity. The standard Apache license is included as a reference. Obtain full applicable upstream copyright notices, license texts and precise patch metadata before publishing. No claim that the baseline is relicensed by this project.
