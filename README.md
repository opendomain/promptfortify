# PromptFortify v0.3.0 — unified GitHub Pages project

**Review AI prompts before you run them.**

PromptFortify combines the portable MIT-licensed prompt auditing skill, local browser scanner and self-contained PromptFortify Link Compressor. It is intended for developers and anyone copying prompts from shared collections, websites, or other AI systems.

Website (after deployment): [PromptFortify.com](https://promptfortify.com/).

## What is included?

- A portable AI agent skill in [skills/promptfortify](skills/promptfortify).
- Python CLI scanners for UTF-8 text, folders, ZIP archives and multiple files, including bounded decoded-content inspection.
- A static GitHub Pages homepage with two prominent options: download the skill or open the web tool.
- The integrated web tool (`docs/p/index.html`) checks, compresses, optionally password-encrypts and shares prompts, opens existing prompt links, and forwards authorized plaintext to Claude, ChatGPT, Gemini or Copilot.
- The original quick browser scanner and JSON report export remain available on the homepage.
- Five agent skill modes: SCAN, CLEAN, OPTIONS, RUN, FORTIFY.
- Automated Python and JavaScript tests and continuous integration.

Both web scanners only implement static checks. They share the skill rule pack, while the compressor also uses its existing additional detectors and acknowledgment gates; their findings and input limits may differ. It does not invoke an AI model, clean or research prompts, execute prompts, validate remote URLs, or sandbox code. The agent skill adds contextual interpretation and a separate approval step for execution. Neither scanner guarantees security.

## Installation

### ChatGPT

Download the skill bundle from the website (or [the checked-in bundle](docs/downloads/promptfortify-skill.zip)). In a ChatGPT environment supporting personal Skills, open the Skills directory and use its create/import feature if available. Otherwise provide the skill files to an agent that supports Skills. Invoke it by name, for example:

```text
@promptfortify SCAN
[Paste candidate prompt here]
```

Availability and import UI depend on your ChatGPT product and workspace.

### Codex

Clone this repository and copy the **entire** skill folder into your project's `.agents/skills/promptfortify/` or your personal `~/.agents/skills/promptfortify/`. Start a new agent session if needed. Invoke `$promptfortify` or ask Codex to use PromptFortify explicitly.

### Claude and Claude Code

Copy the entire folder to `.claude/skills/promptfortify/` in a project or `~/.claude/skills/promptfortify/` for personal use. Invoke `/promptfortify`. The skill is portable, but the exact invocation and tool permissions depend on the agent environment.

For Claude chat, upload the complete skill ZIP using the supported Skills interface when available. Automatic natural-language activation depends on host support.

See the [Codex skills installation conventions](https://developers.openai.com/api/reference/cli) and [Claude Code skills docs](https://code.claude.com/docs/en/skills).

### Python CLI (no third-party packages)

Requires Python 3.10 or later; on Windows use `py -3` or `python`.

```bash
git clone https://github.com/opendomain/promptfortify.git
cd promptfortify
python skills/promptfortify/scripts/scan_prompt.py --file candidate.txt
```

Output is a JSON object with SHA-256, metrics and finding locations. It does not echo matched text, execute commands or call external services. Use `--fail-on high` in CI to exit 1 on high findings; exit 2 denotes an invalid input or a truncated report. The Python scanner accepts at most 2,000,000 UTF-8 bytes.

For pasted text, save it in a plain-text file first rather than interpolating untrusted text into shell commands.

## Workflow

- **SCAN:** inspect security, clarity, encoded content and file relationships without executing.
- **CLEAN:** propose and re-scan safer revisions, preserving the legitimate goal.
- **OPTIONS:** research relevant public sources when useful, ask 3–10 meaningful questions, and derive measurable acceptance criteria.
- **RUN:** approve the exact version and scope separately, execute only approved work, and verify with PASS / FAIL / NOT TESTED evidence.
- **FORTIFY:** orchestrate SCAN → optional CLEAN → OPTIONS → RUN. Say `FORTIFY this script` to activate automatically on hosts that support skill discovery.

### Bundle scanning

```bash
python skills/promptfortify/scripts/scan_bundle.py candidate.zip ./folder prompt.txt --fail-on high
```

The local CLI reads UTF-8 entries without extraction, limits ZIP size, compression ratio, file count and bytes, skips symlinks/encrypted/nested/unsupported entries, and reports incomplete scans (exit 2). Some generated and metadata directories are deliberately excluded. It inspects bounded one-pass Base64, hex, percent, HTML entity and Unicode escape representations, Unicode normalization and Python AST calls. It does not establish safety, inspect arbitrary binary formats, or resolve dependencies. The browser shares heuristic regex rules and bounded decoding but does not implement ZIP or Python AST inspection.

## Development

The website has no build framework or npm dependencies. Python and JavaScript share the same regex definitions, but their regex engines and Unicode/index handling differ. The homepage quick scanner has a 100,000 UTF-16-code-unit input limit. The compressor inspections retain the stricter 50,000-unit limit and fail closed on incomplete review (decoded byte cap: 5 MB). Neither scanner is a substitute for contextual review.

```bash
python tools/build.py
python -m http.server 8000 --directory docs
```

Open http://localhost:8000. The build generates `docs/assets/rules.js`, `docs/downloads/promptfortify-skill.zip`, and the self-contained `docs/p/index.html`. Commit all three generated files whenever source or rules change. The compressor embeds the generated canonical rule pack, so it remains usable without external runtime dependencies. No npm install is needed. Use Node 24+ for compressor tests and Python 3.12 for the combined build/CI.

```bash
python -m unittest discover -s skills/promptfortify/scripts -v
npm test
python tools/test_site.py
python tools/build.py --check
```

## Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for the GitHub Pages setup and Cloudflare DNS steps. The intended repository is `opendomain/promptfortify`, and the Pages publishing source is `main:/docs`. The prebuilt `/docs` directory includes `.nojekyll` and `CNAME`; no build framework, server or separate compressor deployment is required. Use the relative `p/` path, which also works on GitHub project-site URLs.

| Route | Purpose |
|---|---|
| `https://promptfortify.com/` | Main page: skill, web compressor and quick scan |
| `https://promptfortify.com/p/` | Prompt Link Compressor with the shared rule pack |
| `https://promptfortify.com/downloads/promptfortify-skill.zip` | Download the unchanged v0.2.0 skill bundle |

The generated compressor uses the existing b1/t1 legacy decoders and b2/t2/d1/e1 formats; the integration does not change the wire formats. See `compressor/docs/MASTER-PROMPT.md`, `LINK-FORMAT.md`, `SECURITY.md`, and `THIRD-PARTY-NOTICES.md` for specifications and vendor provenance. Web provider formats are provisional; Gemini has a clipboard fallback. See `INTEGRATION-TESTS.md` for verified and unverified checks before release.

## Security and privacy

The site processes prompts locally and does not persist them or execute them. Explicit user-initiated share and provider forwarding can disclose prompt content (including in provider URLs); provider behavior may include submitting the prompt after navigation. Unencrypted fragment links are readable by recipients. The website itself does not upload input during scanning or compression. The input is processed in memory. JSON export by design contains locations and categories, not the source prompt. The static site is publicly hosted; ordinary web access metadata may be logged by the hosting service. Browser extensions, compromised devices, or modified served code are outside this guarantee. The agent-based workflow uses the agent's normal privacy and tool settings.

Always review flagged patterns in context. A clean report is not a safety guarantee. Do not paste real credentials into prompts. Do not approve broader file, network, or tool permissions than necessary.

See [SECURITY.md](SECURITY.md) for reporting security issues.

## License

[MIT](LICENSE) applies to first-party PromptFortify code. The compressor includes bundled third-party libraries and frozen token data under their respective terms. See `compressor/docs/THIRD-PARTY-NOTICES.md`; verify full upstream notices and training-data provenance before public release.
