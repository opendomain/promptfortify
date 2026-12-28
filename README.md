# PromptFortify

**Review AI prompts before you run them.** Website: [promptfortify.com](https://promptfortify.com/)

- **[Prompt compressor](https://promptfortify.com/p/):** checks a prompt in your browser, compresses it into a short link, optionally with a password, and opens it in ChatGPT, Claude, Gemini or Copilot. It can be installed as an app and works offline.
- **[AI skill](plugin/skills/promptfortify):** a deeper review inside the AI tool you already use, with five modes: SCAN, CLEAN, OPTIONS, RUN and FORTIFY.

Both look for common warning patterns. A clean result does not prove a prompt is safe.

## Install the compressor as an app

Open [the compressor](https://promptfortify.com/p/) once while online. Your browser keeps a copy of the page, so it opens without a connection from then on, installed or not.

| Browser | How to install |
|---|---|
| Chrome, Edge | **Install app** on the page, or the install icon in the address bar |
| iPhone, iPad | **Share → Add to Home Screen** |
| Safari on a Mac | **File → Add to Dock** |

Offline you can check, compress, protect and open prompts. AI-service buttons need a connection. When you are online, the app always loads the newest version.

## Install the skill

Download [promptfortify-skill.zip](https://promptfortify.com/downloads/promptfortify-skill.zip), then:

| Tool | Steps | Start it with |
|---|---|---|
| Claude app | **Plugins → Add → Upload plugin**, or **Customize → Skills → + → Create skill → Upload a skill** | `FORTIFY this prompt` |
| ChatGPT | **Skills → Add → Upload from your computer** (not on every plan) | `@promptfortify` |
| Claude Code | Unzip into `~/.claude/skills/`, or `.claude/skills/` in one project | `/promptfortify`, or say `FORTIFY this prompt` |
| Codex | Unzip into `~/.agents/skills/`, or `.agents/skills/` in one project | `$promptfortify` |

The ZIP already contains a `promptfortify` folder, so unzip it straight into the skills folder. Ready-made commands for Claude Code and Codex are [on the website](https://promptfortify.com/#install). Start a new session afterwards. Codex and ChatGPT may not start the skill from a sentence alone, so call it by name there.

| Mode | What it does |
|---|---|
| SCAN | Reviews a prompt, script, ZIP or folder without running it |
| CLEAN | Proposes a safer version and scans it again |
| OPTIONS | Asks about the choices that matter and writes acceptance criteria |
| RUN | Runs the exact version you approve, then checks the result |
| FORTIFY | All of the above, in order |

## Use the scanner from the command line

The skill's scanner also works by itself. It needs Python 3.10 or later and nothing else.

```bash
python plugin/skills/promptfortify/scripts/scan_prompt.py --file prompt.txt
python plugin/skills/promptfortify/scripts/scan_bundle.py candidate.zip ./folder prompt.txt --fail-on high
```

Results are a short JSON summary: each kind of finding, how often it appears and the first positions. Add `--full` for every position. The matched text is never shown. Nothing is executed, extracted or sent anywhere.

| Exit code | Meaning |
|---|---|
| 0 | Finished, with nothing at or above the `--fail-on` level |
| 1 | Something at or above the `--fail-on` level was found |
| 2 | Invalid input, or part of it could not be checked |

Folder scans leave out `.git`, `node_modules`, `__pycache__` and media files, and list them under `excluded`. Add `--strict` to exit with 2 when anything was left out.

## Privacy

The website processes prompts in your browser and never uploads or stores them. The offline copy holds only the page itself. A link contains the whole prompt, so anyone who has an unprotected link can read it. Opening a prompt in an AI service sends it to that service, which may submit it right away. Do not put real passwords or keys in prompts. See the [privacy page](https://promptfortify.com/privacy/).

## Development

You need Python 3.12 and Node 24. There is nothing to install for the build.

```bash
python tools/build.py                                          # regenerate the built files
npm test                                                       # JavaScript tests
python -m unittest discover -s tests                           # Python tests
python tools/test_site.py                                      # links, publishing rules, versions
python -m http.server 8000                                     # preview at http://localhost:8000
```

| Path | Contents |
|---|---|
| `index.html`, `404.html`, `privacy/`, `assets/` | Website pages |
| `plugin/` | The full plugin: a manifest each for Claude and OpenAI, a README and an icon |
| `plugin/skills/promptfortify/` | The skill. Its `scan_prompt.py` holds the detection rules that the browser also uses |
| `compressor/` | Compressor source, frozen third-party code and license texts |
| `plugin-claude/` | The text-only plugin for Anthropic's directory, without the Python scanners |
| `p/`, `licenses/index.html`, `downloads/`, `compressor/src/rules.mjs`, `plugin/LICENSE`, `plugin-claude/` | Built by `tools/build.py`. Commit them, but never edit them by hand |

More detail: [testing](TESTING.md), [deployment](DEPLOYMENT.md), [compressor](compressor/README.md), [link format](compressor/docs/LINK-FORMAT.md), [security notes](compressor/docs/SECURITY.md), [changes](CHANGELOG.md), [reporting a security problem](SECURITY.md).

## License

[MIT](LICENSE) for PromptFortify's own code. The compressor includes other open source software: see the [licenses page](https://promptfortify.com/licenses/).
