"""Validate the prebuilt GitHub Pages tree and the downloadable skill artifact."""
from pathlib import Path
import base64, hashlib, zipfile, re, threading, urllib.request, http.server, functools
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1];SITE=ROOT
class Links(HTMLParser):
    def __init__(self):super().__init__();self.links=[];self.ids=set();self.external=[]
    def handle_starttag(self,t,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.add(a['id'])
        for key in ('href','src'):
            if key in a:self.links.append((t,a[key]))
            if t in ('script','img','link') and a.get(key,'').startswith(('http://','https://')):self.external.append(a[key])

def main():
    assert (SITE/'CNAME').read_text().strip()=='promptfortify.com'
    config=(SITE/'_config.yml').read_text(encoding='utf-8');assert not (SITE/'.nojekyll').exists(),'.nojekyll would disable the _config.yml exclusions'
    for source in ('compressor','skills','tests','tools','"*.md"'):assert f'\n  - {source}\n' in config,source
    home=(SITE/'index.html').read_text(encoding='utf-8');app=(SITE/'p/index.html').read_text(encoding='utf-8')
    parser=Links();parser.feed(home);assert ('a','p/') in parser.links;assert ('a','downloads/promptfortify-skill.zip') in parser.links;assert not parser.external or parser.external==['https://promptfortify.com/']
    for tag,link in parser.links:
        if link.startswith(('http:','https:','#','mailto:')):continue
        assert (SITE/link.split('#')[0]).exists(),link
    child=Links();child.feed(app);assert ('a','../') in child.links;assert ('a','../#skill') in child.links;assert not child.external
    assert 'fonts.googleapis.com' not in app and 'self.claude?.hot' not in app
    scanner=base64.b64decode(re.search(r'id="scanner-code" type="text/plain">([^<]+)',app).group(1)).decode('utf-8')
    generated=(SITE/'assets/rules.js').read_text(encoding='utf-8').replace('export const rules','const rules',1)
    assert generated in scanner and 'mergeSharedFindings' in scanner and 'SharedScan(text)' in scanner
    assert all(x in app for x in ['https://chatgpt.com/','https://gemini.google.com/app','https://copilot.microsoft.com/','https://claude.ai/new'])
    with zipfile.ZipFile(SITE/'downloads/promptfortify-skill.zip') as z:
        assert not z.testzip();assert z.read('promptfortify/SKILL.md')==(ROOT/'skills/promptfortify/SKILL.md').read_bytes()
        for n in z.namelist():
            if n=='promptfortify/LICENSE':continue
            assert z.read(n)==(ROOT/'skills'/n).read_bytes(),n
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*args):pass
    with http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(SITE))) as server:
        threading.Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
        def check(item):
            route,path=item
            with urllib.request.urlopen(base+route,timeout=60) as res:assert res.status==200 and hashlib.sha256(res.read()).digest()==hashlib.sha256(path.read_bytes()).digest(),route
        with ThreadPoolExecutor(4) as pool:list(pool.map(check,[('/',SITE/'index.html'),('/p/',SITE/'p/index.html'),('/downloads/promptfortify-skill.zip',SITE/'downloads/promptfortify-skill.zip'),('/assets/app.js',SITE/'assets/app.js')]))
        server.shutdown()
    print('PASS: homepage routes and navigation, custom domain, generated shared rules, exact skill bundle, compressor provider URLs, and local HTTP serving')
if __name__=='__main__':main()
