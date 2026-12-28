from pathlib import Path
import hashlib,json,re
root=Path(__file__).parent; v=root/'vendor'; s=(v/'baseline.html').read_text(encoding='utf-8')
items={}
for name, marker in [('brotli.js','const WASM_BASE64='),('guard-libs.js','var GuardLibs ='),('guard.js','// Prompt safety check.'),('tokenizer.js','var TokenizerLib ='),('frozen-t1.js','// Token method:')]:
 i=s.index(marker); items[name]=s[i:s.index('</script>',i)]
for n in ['vocabulary','table','tokenizer']:
 m=re.search(r'<script type="text/plain" id="data-'+n+r'">(.*?)</script>',s,re.S);items[n+'.b64']=m.group(1).strip()
for n,x in items.items(): (v/n).write_text(x,encoding='utf-8',newline='')
(v/'vendor-lock.json').write_text(json.dumps({n:hashlib.sha256((v/n).read_bytes()).hexdigest() for n in ['baseline.html',*items]},indent=2)+'\n',encoding='utf-8',newline='\n')
