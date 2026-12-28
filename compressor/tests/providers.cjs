const fs=require('fs'),assert=require('node:assert/strict'),path=require('path');const src=fs.readFileSync(path.join(__dirname,'../src/providers.js'),'utf8');const links=new Function(src+';return webProviderLinks;')();
const prompt='A & B? #foo = 100%\n日本語 👩‍💻 + <markup>\r\n';const results=links(prompt);
assert.equal(results.length,4);
const expected=[['https://chatgpt.com/','q'],['https://gemini.google.com/app','prompt'],['https://copilot.microsoft.com/','q'],['https://claude.ai/new','q']];
for(let i=0;i<4;i++){const p=results[i],u=new URL(p.url);assert.equal(u.origin+u.pathname,expected[i][0]);assert.equal(u.searchParams.get(expected[i][1]),prompt);assert.equal([...u.searchParams].length,1);assert.equal(u.hash,'');assert.equal(p.fits,true);const max=[16000,16000,8000,16000][i],n=max-(p.base+'?'+p.parameter+'=').length,edge=' '.repeat(2000)+'x'.repeat(n-6000);assert.equal(links(edge)[i].url.length,max);assert.equal(links(edge)[i].fits,true);assert.equal(links(edge+'x')[i].fits,false);}
for(const i of [0,1,3]){assert.equal(links('x'.repeat(14000))[i].fits,true);assert.equal(links('x'.repeat(14001))[i].fits,false)}
assert.equal(results[1].status,'experimental');assert.throws(()=>links('\uD800'));console.log('PASS all four provider URL encodings, Unicode and special characters, 16,000-character limits (8,000 for Copilot), Gemini experimental label, invalid Unicode rejection');
