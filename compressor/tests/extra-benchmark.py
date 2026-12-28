"""Compare two unavailable-to-this-build browser candidates in native tools. No runtime inclusion."""
import json,lzma,base64,subprocess,time
samples=['Plan three days in Lisbon.','\ufeffhello\r\n日本語 👩‍💻 العربية\n','A'*12000,'function f(x) { return x + 1; }\n'*80,'An original prompt with accents: café, fiancé, naïve.']
rows=[]
for s in samples:
 b=s.encode();start=time.monotonic();l=lzma.compress(b,format=lzma.FORMAT_ALONE,preset=9);lm=round((time.monotonic()-start)*1000,2)
 output=subprocess.run(['node','-e',"const z=require('zlib'),f=require('fs');const t=performance.now();const a=z.zstdCompressSync(f.readFileSync(0),{params:{[z.constants.ZSTD_c_compressionLevel]:19}});console.log(JSON.stringify({bytes:a.length,ms:performance.now()-t}))"],input=b,stdout=subprocess.PIPE,check=True)
 z=json.loads(output.stdout);size=lambda n:25+(4*n+2)//3
 rows.append({'sample':s[:30],'bytes':len(b),'theoretical_lzma_alone_fragment':size(len(l)),'lzma_ms':lm,'theoretical_zstd_fragment':size(z['bytes']),'zstd_ms':round(z['ms'],2)})
print(json.dumps(rows,ensure_ascii=False,indent=2))
