"""Validate the published files, the skill ZIP and the generated compressor without a browser."""
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
import base64, functools, hashlib, http.server, json, re, struct, subprocess, threading, urllib.request, zipfile

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://promptfortify.com/'
PUBLISHED = ['index.html', '404.html', 'p/index.html', 'licenses/index.html', 'privacy/index.html']
read = lambda name: (ROOT / name).read_text(encoding='utf-8')

class Page(HTMLParser):
    def __init__(self, name):
        super().__init__(); self.links = []; self.ids = set(); self.loaded = []; self.feed(read(name))
    def handle_starttag(self, tag, attrs):
        a = dict(attrs); self.ids.add(a.get('id'))
        for key in ('href', 'src'):
            if key in a:
                self.links.append(a[key])
                if tag in ('script', 'img') or tag == 'link' and a.get('rel') != 'canonical': self.loaded.append(a[key])

def check_pages():
    for name in PUBLISHED:
        page = Page(name)
        assert not [u for u in page.loaded if u.startswith(('http:', 'https:'))], f'{name} loads something from another site'
        for link in page.links:
            if link.startswith(('http:', 'https:', 'mailto:', 'data:')): continue
            path, _, anchor = link.partition('#')
            target = ROOT / path.lstrip('/') if path.startswith('/') else (ROOT / name).parent / path if path else ROOT / name
            target = target / 'index.html' if target.is_dir() else target
            assert target.is_file(), f'{name}: broken link {link}'
            if anchor: assert anchor in Page(target.relative_to(ROOT).as_posix()).ids, f'{name}: missing anchor {link}'
    home = Page('index.html').links
    assert 'p/' in home and 'downloads/promptfortify-skill.zip' in home and '../licenses/' in Page('p/index.html').links
    for url in re.findall(r'<loc>([^<]+)</loc>', read('sitemap.xml')):
        assert url.startswith(SITE) and (ROOT / url[len(SITE):] / 'index.html').is_file(), url
    assert (ROOT / 'assets/preview.png').is_file()

def check_publishing():
    assert read('CNAME').strip() == 'promptfortify.com'
    assert not (ROOT / '.nojekyll').exists(), '.nojekyll would disable the _config.yml exclusions'
    config = read('_config.yml')
    for source in ('compressor', 'plugin', 'plugin-claude', 'tests', 'tools', '"*.md"'): assert f'\n  - {source}\n' in config, source
    public = {'index.html', '404.html', 'robots.txt', 'sitemap.xml', 'CNAME', '_config.yml', 'p', 'assets', 'downloads', 'licenses', 'privacy'}
    top = {f.split('/')[0] for f in subprocess.run(['git', 'ls-files'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()}
    for entry in top - public:
        assert entry.startswith('.') or entry.endswith('.md') or f'\n  - {entry}\n' in config + '\n', f'{entry} would be published; exclude it in _config.yml'

def check_compressor():
    app = read('p/index.html')
    scanner = base64.b64decode(re.search(r'id="scanner-code" type="text/plain">([^<]+)', app).group(1)).decode('utf-8')
    assert read('compressor/src/rules.mjs').replace('export const rules', 'const rules', 1) in scanner and 'SharedScan(text)' in scanner
    for url in ('https://chatgpt.com/', 'https://gemini.google.com/app', 'https://copilot.microsoft.com/', 'https://claude.ai/new'): assert url in app

def check_app():
    """The install manifest, its icons and the script that keeps the offline copy."""
    app, manifest, worker = read('p/index.html'), json.loads(read('p/app.webmanifest')), read('p/sw.js')
    assert manifest['start_url'] == manifest['scope'] == './' and manifest['display'] == 'standalone' and manifest['name'] and manifest['short_name']
    for icon in manifest['icons']:
        data = (ROOT / 'p' / icon['src']).read_bytes(); assert data[:8] == b'\x89PNG\r\n\x1a\n', icon
        assert '{}x{}'.format(*struct.unpack('>II', data[16:24])) == icon['sizes'], icon
    assert {'192x192', '512x512'} <= {i['sizes'] for i in manifest['icons']} and any(i.get('purpose') == 'maskable' for i in manifest['icons'])
    for part in ('<link rel="manifest" href="app.webmanifest">', "manifest-src 'self'", "worker-src 'self' blob:", "connect-src 'none'", "register('sw.js')"): assert part in app, part
    assert 'http' not in worker and 'importScripts' not in worker, 'the offline script must not contact other sites'

def check_skill():
    with zipfile.ZipFile(ROOT / 'downloads/promptfortify-skill.zip') as z:
        assert not z.testzip()
        for n in z.namelist():
            source = ROOT / 'LICENSE' if n == 'promptfortify/LICENSE' else ROOT / 'plugin/skills' / n
            assert z.read(n) == source.read_bytes(), n

def check_plugin():
    """The parts of the skill spec and of the Anthropic and OpenAI directory rules that can be checked offline."""
    shared, claude = json.loads(read('plugin/plugin.json')), json.loads(read('plugin/.claude-plugin/plugin.json'))
    for key in ('name', 'version', 'description', 'author', 'homepage', 'repository', 'license', 'keywords'): assert shared[key] == claude[key], f'the two manifests differ: {key}'
    listing = shared['extensions']['com.openai']['interface']
    for key, limit in {'displayName': 30, 'shortDescription': 30, 'longDescription': 4000, 'developerName': 80}.items(): assert 0 < len(listing[key]) <= limit, key
    assert len(listing['defaultPrompt']) <= 3 and all(len(p) <= 128 for p in listing['defaultPrompt'])
    for key in ('composerIcon', 'logo'):
        icon = (ROOT / 'plugin' / listing[key]).read_bytes(); size = [int.from_bytes(icon[i:i + 4], 'big') for i in (16, 20)]
        assert icon[:4] == b'\x89PNG' and size[0] == size[1] and 512 <= size[0] <= 2048, f'{key} must be a square PNG of 512 to 2048 pixels'
    assert listing['privacyPolicyURL'] == SITE + 'privacy/'
    assert len(re.sub(r'```.*?```', '', read('plugin/README.md'), flags=re.S).split()) >= 40 and read('plugin/LICENSE') == read('LICENSE')
    header, body = re.fullmatch(r'---\n(.*?)\n---\n(.*)', read('plugin/skills/promptfortify/SKILL.md'), re.S).groups()
    fields = dict(line.split(': ', 1) for line in header.splitlines())
    assert fields['name'] == 'promptfortify' and 0 < len(fields['description']) <= 1024 and not re.search('[<>]', header) and body.count('\n') < 500
    assert set(fields) <= {'name', 'description', 'license', 'compatibility', 'metadata', 'allowed-tools'}
    for f in subprocess.run(['git', 'ls-files', '-s', 'plugin'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines(): assert not f.startswith('120000'), 'symbolic link in the plugin'

def check_plugin_claude():
    """Anthropic's rules for publishers that are not Verified, as other publishers report them. Only the portal checks them all."""
    folder = ROOT / 'plugin-claude'; files = {f.relative_to(folder).as_posix(): f for f in folder.rglob('*') if f.is_file()}
    skill = 'skills/promptfortify/'
    assert set(files) == {'.claude-plugin/plugin.json', '.claude-plugin/icon.png', 'LICENSE', 'README.md', skill + 'SKILL.md', *(skill + f'references/{n}.md' for n in ('review', 'verification', 'workflows'))}, sorted(files)
    texts = {n: f.read_bytes().decode('utf-8') for n, f in files.items() if not n.endswith('.png')}
    assert sum(f.stat().st_size for n, f in files.items() if n in texts) <= 500 * 1024
    for name, text in texts.items():
        assert not text.startswith('#!') and '\0' not in text, name
        found = re.search(r'scripts/|scan_\w+|\bpython|\binstall|\bnpm\b|\bnpx\b|\bpip\b|\bcurl\b|\bbash\b|\$[A-Za-z{(]|\.claude/|\.agents/|!`|&#', text, re.I)
        assert not found, f'{name}: {found.group()!r} may be refused'
        for link in re.findall(r'\]\((?!https:)([^)]+)\)', text): assert (files[name].parent / link).is_file(), f'{name}: broken link {link}'
    assert set(json.loads(texts['.claude-plugin/plugin.json'])) <= {'name', 'displayName', 'version', 'description', 'license', 'author'}
    header = re.match(r'---\n(.*?)\n---\n', texts[skill + 'SKILL.md'], re.S).group(1)
    assert [line.split(':')[0] for line in header.splitlines()] == ['name', 'license', 'description'] and len(texts['README.md'].split()) >= 40

def check_versions():
    versions = {json.loads(read(f))['version'] for f in ('package.json', 'compressor/package.json', 'compressor/package-lock.json', 'plugin/plugin.json', 'plugin/.claude-plugin/plugin.json', 'plugin-claude/.claude-plugin/plugin.json')}
    versions.add(re.search(r'^## ([0-9.]+)', read('CHANGELOG.md'), re.M).group(1))
    assert len(versions) == 1, f'versions differ: {versions}'

def check_serving():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args): pass
    with http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(ROOT))) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        def fetch(item):
            route, file = item
            with urllib.request.urlopen(f'http://127.0.0.1:{server.server_port}{route}', timeout=60) as res:
                assert res.status == 200 and hashlib.sha256(res.read()).digest() == hashlib.sha256((ROOT / file).read_bytes()).digest(), route
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(fetch, [('/', 'index.html'), ('/p/', 'p/index.html'), ('/p/sw.js', 'p/sw.js'), ('/p/app.webmanifest', 'p/app.webmanifest'), ('/licenses/', 'licenses/index.html'), ('/privacy/', 'privacy/index.html'), ('/downloads/promptfortify-skill.zip', 'downloads/promptfortify-skill.zip')]))
        server.shutdown()

if __name__ == '__main__':
    for check in (check_pages, check_publishing, check_compressor, check_app, check_skill, check_plugin, check_plugin_claude, check_versions, check_serving):
        check(); print('PASS', check.__name__[6:], flush=True)
