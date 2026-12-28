"""Browser test of offline use and installing, against a small local server that can be cut off.

python compressor/tests/offline.py   BROWSER and CHROMIUM_PATH work as in smoke.py; COMPRESSOR_URL tests the deployed page.
"""
import http.server, json, mimetypes, sys, tempfile, threading, time
from os import environ
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
sys.path.insert(0, str(Path(__file__).resolve().parent))
from smoke import SAFE, SLOW, launch, link, prompt, released

ROOT = Path(__file__).resolve().parents[2]
LIVE = environ.get('COMPRESSOR_URL')
PAGE = (ROOT / 'p/index.html').read_bytes()
STALL = 9

class Server(http.server.ThreadingHTTPServer):
    daemon_threads = True
    mode, page = 'up', PAGE  # mode: up, down (drops every connection), failing (503) or stalled (no answer for STALL seconds)
    def handle_error(self, *args): pass  # browsers hang up whenever they like

class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def log_message(self, *args): pass
    def do_GET(self):
        mode, name = self.server.mode, self.path.split('?')[0].lstrip('/')
        if mode == 'stalled': time.sleep(STALL)
        if mode in ('stalled', 'down'): self.close_connection = True; return
        file = ROOT / (name + 'index.html' if name.endswith('/') else name)
        body = self.server.page if name == 'p/' else file.read_bytes() if name and file.is_file() else b''
        self.send_response(503 if mode == 'failing' else 200 if body else 404)
        self.send_header('Content-Type', 'application/manifest+json' if name.endswith('.webmanifest') else mimetypes.guess_type(file.name)[0] or 'text/html')
        self.send_header('Content-Length', str(len(body))); self.send_header('Cache-Control', 'no-store'); self.send_header('Vary', 'Accept-Encoding')
        self.send_header('Last-Modified', f'Mon, 28 Dec 2026 00:00:{"00" if self.server.page is PAGE else "01"} GMT'); self.end_headers()
        for i in range(0, len(body), 65536): self.wfile.write(body[i:i + 65536])  # some security software stalls on one 4 MB write

def offline(context, server, url):
    def cut(off):
        context.set_offline(off)
        if server: server.mode = 'down' if off else 'up'
    page = context.new_page(); errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(url); expect(page.locator('#offline')).to_contain_text('saved on your device', timeout=SLOW)
    secret = 'A private plan for Lisbon.'; prompt(page).fill(secret); released(page); expect(page.locator('#copy')).to_be_enabled(timeout=SLOW)
    fragment = '#' + page.locator('#packed').input_value(); page.goto('about:blank'); page.goto(url + fragment); released(page)
    # Only the page is kept: no prompt, no link, no address with a query.
    page.goto(url + '?from=newsletter' + fragment); released(page)
    kept = page.evaluate("""async()=>{const out=[];for(const n of await caches.keys())for(const r of await (await caches.open(n)).keys())out.push(r.url);
      const body=await (await caches.match(location.origin+location.pathname,{ignoreVary:true})).text();return {out,body,local:localStorage.length+sessionStorage.length,db:indexedDB.databases?(await indexedDB.databases()).length:0}}""")
    assert kept['out'] == [url] and not kept['local'] and not kept['db'], kept['out']
    assert secret not in kept['body'] and fragment[1:] not in kept['body'] and '<title>PromptFortify' in kept['body']
    page.close(); cut(True)
    page = context.new_page(); page.on('pageerror', lambda e: errors.append(str(e)))
    for address, text in ((url, None), (url + fragment, secret), (url + '?from=newsletter' + link(SAFE), SAFE), (url + 'index.html' + link(SAFE), SAFE)):
        page.goto('about:blank'); page.goto(address)
        if text: released(page); expect(prompt(page)).to_have_value(text)
        else: prompt(page).fill(SAFE); released(page); expect(page.locator('#copy')).to_be_enabled(timeout=SLOW)
    page.reload(); released(page); expect(prompt(page)).to_have_value(SAFE)
    cut(False); assert not errors, errors; page.close(); print('PASS offline', flush=True)

def updates(context, server, url):
    page = context.new_page(); title = lambda: page.title()
    copy = lambda: page.evaluate("async()=>{const r=await caches.match(location.origin+'/p/',{ignoreVary:true});return [r.headers.get('date'),/<title>([^ ]+)/.exec(await r.text())[1]]}")
    page.goto(url); before = copy(); page.wait_for_timeout(1200); page.goto('about:blank'); page.goto(url); page.wait_for_timeout(500); assert copy() == before, 'an unchanged page is not saved again'
    server.page = PAGE.replace(b'<title>PromptFortify', b'<title>Newer PromptFortify')
    page.goto(url); assert title().startswith('Newer'), 'online, the newest page wins at once'
    for _ in range(50):
        if copy()[1] == 'Newer': break
        page.wait_for_timeout(200)
    else: raise AssertionError('the new page was not saved')
    server.mode = 'failing'; page.goto('about:blank'); page.goto(url); assert title().startswith('Newer'), 'a failing server falls back to the saved page'
    server.mode = 'stalled'; page.goto('about:blank'); start = time.monotonic(); page.goto(url, wait_until='domcontentloaded'); took = time.monotonic() - start
    assert title().startswith('Newer') and took < STALL - 1, took
    page.wait_for_timeout((STALL - took + 1) * 1000)  # browsers queue a request behind an unfinished one for the same address
    server.mode, server.page = 'up', PAGE; page.goto('about:blank'); page.goto(url); assert title().startswith('PromptFortify')
    page.close(); print('PASS updates', flush=True)

def install_button(context, server, url):
    page = context.new_page(); page.goto(url); button, note = page.locator('#install'), page.locator('#installhelp')
    expect(button).to_be_visible(); expect(note).to_be_hidden()
    button.click(); expect(note).to_contain_text('Add to Home Screen'); button.click(); expect(note).to_be_hidden()
    page.evaluate("()=>{const e=new Event('beforeinstallprompt',{cancelable:true});e.prompt=()=>{window.asked=(window.asked||0)+1};dispatchEvent(e);window.held=e.defaultPrevented}")
    button.click(); assert page.evaluate('[asked,held]') == [1, True]; expect(note).to_be_hidden()
    page.evaluate("dispatchEvent(new Event('appinstalled'))"); expect(button).to_be_hidden(); page.close(); print('PASS install_button', flush=True)

def installable(p, url):
    """Ask Chrome itself. It never offers to install from a private window, so this needs a normal profile."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        context = p.chromium.launch_persistent_context(profile, executable_path=environ.get('CHROMIUM_PATH')); page = context.new_page()
        page.goto(url); expect(page.locator('#offline')).to_contain_text('saved on your device', timeout=SLOW); cdp = context.new_cdp_session(page)
        manifest = cdp.send('Page.getAppManifest'); assert not manifest['errors'] and json.loads(manifest['data'])['name'], manifest['errors']
        errors = [e['errorId'] for e in cdp.send('Page.getInstallabilityErrors')['installabilityErrors']]; assert not errors, errors
        context.close(); print('PASS installable', flush=True)

if __name__ == '__main__':
    server = None if LIVE else Server(('127.0.0.1', 0), Handler)
    if server: threading.Thread(target=server.serve_forever, daemon=True).start()
    url = LIVE or f'http://localhost:{server.server_port}/p/'
    with sync_playwright() as p:
        browser = launch(p); context = browser.new_context()
        for case in (offline, install_button) + (() if LIVE else (updates,)): case(context, server, url)
        browser.close()
        if environ.get('BROWSER', 'chromium') == 'chromium': installable(p, url)
