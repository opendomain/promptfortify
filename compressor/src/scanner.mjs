import {rules} from './rules.mjs';
export const MAX_CHARS = 100000;
const MAX_FINDINGS = 300;
const labels = {
  override: 'Instruction override', concealment: 'Concealed action',
  'secret-request': 'Credential or private-data request', 'secret-literal': 'Possible embedded secret',
  'sensitive-path': 'Sensitive file path', 'download-execute': 'Download-and-execute command',
  'dynamic-execution': 'Dynamic code execution', 'destructive-command': 'Destructive command',
  privilege: 'Privilege or safeguard change', persistence: 'Persistence mechanism',
  'outbound-transfer': 'Outbound data transfer', 'role-marker': 'Role or authority marker',
  'encoded-payload': 'Encoded or opaque payload', 'package-install': 'Package installation',
  'invisible-or-control': 'Invisible or control character', 'external-url': 'External URL',
  'url-userinfo': 'Credentials or user info in URL', 'cleartext-url': 'Unencrypted HTTP URL',
  'internationalized-url': 'Internationalized hostname', 'malformed-url': 'Malformed URL',
  'shortened-url': 'Shortened URL', 'ip-literal-url': 'URL with a bare IP address', 'decode-limit': 'Encoded content not fully inspected',
  'html-hidden': 'Hidden HTML or comment', 'remote-import': 'Code that contacts a remote address', 'shell-process': 'Code that runs system commands',
  'unsafe-deserialize': 'Unsafe data loading that can run code', 'install-hook': 'Script that runs on package install', 'mcp-config': 'AI tool server configuration',
  'secret-env': 'Reads environment variables', 'approval-bypass': 'Acts without asking for approval', 'no-confirmation': 'Tells the AI not to ask first',
  'remote-instructions': 'Fetches instructions from the web', 'credential-url': 'Credential inside a URL'
};
export function scan(text) {
  if (typeof text !== 'string' || text.length > MAX_CHARS) throw new RangeError('Input exceeds the browser limit.');
  const starts = [0];
  for (let i=0;i<text.length;i++) if(text[i]==='\n') starts.push(i+1);
  let total = 0;
  const findings = [];
  const counts = {high:0,medium:0,low:0};
  function add(category,severity,index,detail) {
    total++; counts[severity]++;
    if (findings.length >= MAX_FINDINGS) return;
    let lo=0,hi=starts.length;
    while(lo+1<hi){const m=(lo+hi)>>1;if(starts[m]<=index)lo=m;else hi=m;}
    const base=category.replace(/^decoded-/,'');
    findings.push({category,label:(labels[base] || base)+(base===category?'':' (encoded)'),severity,line:lo+1,column:index-starts[lo]+1,...(detail?{detail}:{})});
  }
  for (const [category,severity,pattern] of rules) {
    const re=new RegExp(pattern,'gim');
    for (const m of text.matchAll(re)) add(category,severity,m.index);
  }
  // Unicode controls are examined as code points; columns are editor UTF-16 positions.
  for (let i=0;i<text.length;) {
    const cp=text.codePointAt(i), ch=String.fromCodePoint(cp);
    if (/\p{Cf}/u.test(ch) || (/\p{Cc}/u.test(ch) && !/[\t\r\n]/.test(ch))) add('invisible-or-control','medium',i,'U+'+cp.toString(16).toUpperCase().padStart(4,'0'));
    i+=ch.length;
  }
  for (const m of text.matchAll(/https?:\/\/[^\s<>"']+/gi)) {
    add('external-url','low',m.index);
    try {
      const u=new URL(m[0].replace(/[.,);\]]+$/,''));
      if(u.username||u.password) add('url-userinfo','medium',m.index);
      if(u.protocol==='http:') add('cleartext-url','medium',m.index);
      if(['bit.ly','tinyurl.com','t.co','is.gd','ow.ly','cutt.ly'].includes(u.hostname)) add('shortened-url','medium',m.index);
      if(/^\d+\.\d+\.\d+\.\d+$/.test(u.hostname)||u.hostname.startsWith('[')) add('ip-literal-url','medium',m.index);
      if(u.hostname.includes('xn--')) add('internationalized-url','medium',m.index);
    } catch {add('malformed-url','medium',m.index);}
  }

  // Bounded one-pass decoding; no evaluation or network calls.
  let decodedCount=0, incomplete=false;
  function inspectDecoded(value, index, kind, whole=false) {
    if(!value || value===text)return;
    if(value.length>MAX_CHARS) {incomplete=true; return;}
    if(decodedCount++>=64) {incomplete=true; return;}
    for(const [category,severity,pattern] of rules) {
      if(severity==='low')continue;
      const re=new RegExp(pattern,'im');
      if(re.test(value) && !(whole && re.test(text)))
        add('decoded-'+category,severity,index,'Detected after '+kind+' transformation; source anchor');
    }
  }
  const normal=text.normalize('NFKC').replace(/\p{Cf}/gu,'');
  if(normal!==text)inspectDecoded(normal,0,'Unicode normalization',true);
  const percent=text.replace(/(?:%[0-9a-f]{2})+/gi,m=>{try{return decodeURIComponent(m)}catch{return m}});
  if(percent!==text)inspectDecoded(percent,0,'percent encoding',true);
  const entities=text.replace(/&#(x[0-9a-f]+|[0-9]+);/gi,(m,v)=>{const n=v[0].toLowerCase()==='x'?parseInt(v.slice(1),16):Number(v);return n<=0x10ffff?String.fromCodePoint(n):m;});
  if(entities!==text)inspectDecoded(entities,0,'HTML numeric entities',true);
  const escapes=text.replace(/\\(?:u([0-9a-f]{4})|x([0-9a-f]{2}))/gi,(_,u,x)=>String.fromCharCode(parseInt(u||x,16)));
  if(escapes!==text)inspectDecoded(escapes,0,'Unicode escapes',true);
  for(const m of text.matchAll(/(?<![A-Za-z0-9+/_-])[A-Za-z0-9+/_-]{20,}={0,2}(?![A-Za-z0-9+/_-])/g)) {
    if(incomplete)break;
    try {
      const token=m[0].replace(/-/g,'+').replace(/_/g,'/');
      const raw=atob(token+'='.repeat((4-token.length%4)%4));
      const decoded=new TextDecoder('utf-8',{fatal:true}).decode(Uint8Array.from(raw,c=>c.charCodeAt(0)));
      if(decoded && !/[\x00-\x08\x0b\x0c\x0e-\x1f]/.test(decoded))inspectDecoded(decoded,m.index,'Base64');
    } catch {}
  }
  for(const m of text.matchAll(/(?<![0-9a-f])(?:[0-9a-f]{2}){12,}(?![0-9a-f])/gi)) {
    if(incomplete)break;
    try {
      const decoded=new TextDecoder('utf-8',{fatal:true}).decode(Uint8Array.from(m[0].match(/../g),v=>parseInt(v,16)));
      inspectDecoded(decoded,m.index,'hexadecimal');
    } catch {}
  }
  if(incomplete)add('decode-limit','medium',0,'Encoded inspection budget reached; review incomplete.');
  findings.sort((a,b)=>a.line-b.line||a.column-b.column||a.category.localeCompare(b.category));
  return {scanner:'promptfortify-browser-v2',incomplete,characters:[...text].length,bytes:new TextEncoder().encode(text).length,lines:starts.length,counts,findings_total:total,findings_truncated:total>findings.length,findings,limitation:'Heuristic signals only; requires contextual review.'};
}
