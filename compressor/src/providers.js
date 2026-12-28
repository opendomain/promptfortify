// Provider-specific URL construction. All prompts are encoded as a single query value.
// Web behavior is provider-controlled and can change; Gemini's parameter is experimental.
// limit: longest full address, measured 2026-12-28. ChatGPT and Claude accepted 32,000 characters and Gemini about 16,400;
// Copilot redirects to copilot.com, which answers anything over about 8,190 with an error page.
// Claude cuts prompts at about 14,000 characters (documented for its desktop app), so longer ones are never put in an address.
const PROMPT_LIMIT=14000;
const WEB_PROVIDERS=Object.freeze([
  {name:'ChatGPT',base:'https://chatgpt.com/',parameter:'q',status:'reported',limit:16000},
  {name:'Gemini',base:'https://gemini.google.com/app',parameter:'prompt',status:'experimental',limit:16000},
  {name:'Copilot',base:'https://copilot.microsoft.com/',parameter:'q',status:'reported',limit:8000},
  {name:'Claude',base:'https://claude.ai/new',parameter:'q',status:'reported',limit:16000}
]);
function webProviderLinks(prompt){
  const encoded=encodeURIComponent(prompt);
  return WEB_PROVIDERS.map(p=>{const url=p.base+'?'+p.parameter+'='+encoded;return {...p,url,fits:url.length<=p.limit&&prompt.length<=PROMPT_LIMIT}});
}
