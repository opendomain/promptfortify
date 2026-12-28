// Isolated, opaque-origin scanner document. Both rule sets run locally without model calls.
addEventListener('message',e=>{
  if(e.source!==parent||!e.data||e.data.op!=='scan')return;
  const {id,text}=e.data;
  try{
    if(typeof text!=='string'||text.length>50000)throw Error('Scan exceeds 50,000 UTF-16 units; split the prompt. No incomplete scan can be released.');
    const start=performance.now(),guard=Guard.checkPrompt(text);
    if(guard.some(x=>['long','slow','error'].includes(x.id)))throw Error('Scanner did not finish; shorten or simplify prompt');
    const findings=mergeSharedFindings(guard,SharedScan(text));
    if(performance.now()-start>3500)throw Error('Scanner exceeded its processing budget; shorten or simplify prompt');
    parent.postMessage({scan:true,id,ok:true,findings,cleaned:Guard.removeHidden(text)},'*');
  }catch(error){parent.postMessage({scan:true,id,ok:false,error:String(error.message||error)},'*')}
});
parent.postMessage({scanReady:true},'*');
