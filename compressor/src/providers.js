// Provider-specific URL construction. All prompts are encoded as a single query value.
// Web behavior is provider-controlled and can change; Gemini's parameter is experimental.
const WEB_PROVIDER_LIMIT=8000;
const WEB_PROVIDERS=Object.freeze([
  {name:'ChatGPT',base:'https://chatgpt.com/',parameter:'q',status:'reported'},
  {name:'Gemini',base:'https://gemini.google.com/app',parameter:'prompt',status:'experimental'},
  {name:'Copilot',base:'https://copilot.microsoft.com/',parameter:'q',status:'reported'},
  {name:'Claude',base:'https://claude.ai/new',parameter:'q',status:'reported'}
]);
function webProviderLinks(prompt){
  const encoded=encodeURIComponent(prompt);
  return WEB_PROVIDERS.map(p=>{const url=p.base+'?'+p.parameter+'='+encoded;return {...p,url,fits:url.length<=WEB_PROVIDER_LIMIT}});
}
