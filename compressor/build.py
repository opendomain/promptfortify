from pathlib import Path
import argparse,json,base64,hashlib
r=Path(__file__).resolve().parent; v=r/'vendor';src=r/'src'; site=r.parent  # also the published site root
parser=argparse.ArgumentParser(description='Build the single-file PromptFortify compressor.')
parser.add_argument('--output',type=Path,default=site/'p/index.html')
parser.add_argument('--rules',type=Path,default=src/'rules.mjs')
parser.add_argument('--scanner',type=Path,default=src/'scanner.mjs')
a=parser.parse_args()
lock=json.loads((v/'vendor-lock.json').read_text(encoding='utf-8'))
for n,h in lock.items():
    if hashlib.sha256((v/n).read_bytes()).hexdigest()!=h: raise SystemExit(f'Frozen source hash mismatch: {n}')
read=lambda n:(src/n).read_text(encoding='utf-8'); vendor=lambda n:(v/n).read_text(encoding='utf-8')
worker='const DATA='+json.dumps({n:vendor(n+'.b64') for n in ['vocabulary','table','tokenizer']})+';\n'+ '\n'.join(vendor(n) for n in ['brotli.js','tokenizer.js','frozen-t1.js'])+'\n'+read('codec-worker.js')
# Use exactly the same rules as the skill's Python scanner. Inline in an isolated scope; no runtime fetch.
rules=a.rules.read_text(encoding='utf-8').replace('export const rules','const rules',1)
shared=a.scanner.read_text(encoding='utf-8'); expected="import {rules} from './rules.mjs';"
if expected not in shared: raise SystemExit('Unexpected shared scanner module structure; review bundler')
shared=shared.replace(expected,'',1).replace('export const MAX_CHARS','const MAX_CHARS',1).replace('export function scan','function scan',1)
if 'export ' in shared or 'import ' in shared: raise SystemExit('Unexpected import/export in shared scanner')
scanner=vendor('guard-libs.js')+'\n'+vendor('guard.js')+'\nconst SharedScan=(()=>{\n'+rules+'\n'+shared+'\nreturn scan;})();\n'+read('shared-findings.js')+'\n'+read('scanner-bridge.js')
b64=lambda s:base64.b64encode(s.encode('utf-8')).decode('ascii'); app=read('format.js')+'\n'+read('providers.js')+'\n'+read('app.js');app=app.replace("atob($('worker-code').textContent.trim())","dec.decode(Uint8Array.from(atob($('worker-code').textContent.trim()),c=>c.charCodeAt(0)))").replace("atob($('scanner-code').textContent.trim())","dec.decode(Uint8Array.from(atob($('scanner-code').textContent.trim()),c=>c.charCodeAt(0)))")
html=read('index.html').replace('/* CSS */',read('style.css')).replace('__WORKER__',b64(worker)).replace('__SCANNER__',b64(scanner)).replace('/* APP */',app).replace('__ICON__',base64.b64encode((site/'assets/icon-32.png').read_bytes()).decode('ascii'))
assert '__ICON__' not in html and '__WORKER__' not in html and '__SCANNER__' not in html
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_bytes(html.encode('utf-8'))
for n in ('sw.js','app.webmanifest'): (a.output.parent/n).write_bytes((src/n).read_bytes())  # offline copy and installing
print('Built compressor',len(html.encode()),'bytes')
