// Combine the compressor's existing Guard with the canonical PromptFortify scanner.
// Preserve Guard's context-sensitive Unicode handling and require individual approval for new high findings.
function mergeSharedFindings(guardFindings, report) {
  if (report.incomplete || report.findings_truncated) throw Error('PromptFortify scanner budget reached; the review is incomplete.');
  const findings=guardFindings.map(f=>({...f,by:[...f.by]}));
  const aliases={override:['override'],concealment:['secret'],'secret-request':['steal','leak'],'sensitive-path':['files'],'download-execute':['commands'],'destructive-command':['commands'],'dynamic-execution':['dynamic'],'role-marker':['tokens'],'outbound-transfer':['beacon'],privilege:['jailbreak']};
  const grouped=new Map();
  for(const f of report.findings) {
    // The original Guard handles legitimate Arabic/Indic/emoji controls with context;
    // generic Cf warnings from the quick scanner must not override that treatment.
    if(f.category==='invisible-or-control')continue;
    if(f.category==='decode-limit')throw Error('Incomplete decoded-content scan');
    const old=grouped.get(f.category);
    if(old){old.count++;continue}
    grouped.set(f.category,{...f,count:1});
  }
  for(const f of grouped.values()) {
    const cat=f.category.replace(/^decoded-/,''),level=f.severity==='high'?'block':'warn';
    const existing=findings.find(x=>(aliases[cat]||[]).includes(x.id));
    const loc='L'+f.line+':'+f.column+(f.count>1?' (+'+(f.count-1)+' occurrences)':'');
    if(existing){
      const source='PromptFortify shared rules · '+loc;
      if(!existing.by.includes(source))existing.by.push(source);
      if(level==='block')existing.level='block';
    }else{
      findings.push({id:'pf-'+f.category,group:'PromptFortify shared rules',level,title:f.label+(f.category.startsWith('decoded-')?' · disguised content':'')+' · '+loc,sample:'',by:['PromptFortify skill rule pack']});
    }
  }
  return findings.sort((a,b)=>(a.level==='warn')-(b.level==='warn'));
}
