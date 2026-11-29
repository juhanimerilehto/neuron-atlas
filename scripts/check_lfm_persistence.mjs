import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import vm from 'node:vm';
const root=new URL('../site-source/',import.meta.url);
const source=await readFile(new URL('lfm-persistence.js',root),'utf8');
const nodes=new Map();
for(const id of ['checkpoint','mode','branch','progress','matrix','prompt-picker','prompt','eligibility','joined','download'])nodes.set(id,{value:'',innerHTML:'',textContent:'',checked:false,disabled:false,hidden:true,addEventListener(){}});
nodes.get('checkpoint').value='original';nodes.get('mode').value='geopolitical';nodes.get('branch').value='8';
const context={window:{},document:{getElementById:id=>nodes.get(id)},fetch:async path=>{
  assert.ok(!path.includes('..')&&!path.includes('://'));
  try{return {ok:true,json:async()=>JSON.parse(await readFile(new URL(path,root),'utf8'))}}catch{return {ok:false}}
}};
vm.runInNewContext(source,context);await context.window.lfmPersistence.ready;
const progress=JSON.parse(await readFile(new URL('campaign-progress-lfm-inquiry.json',root),'utf8'));
const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let checked=0,ineligible=0,common=0;
if(progress.review_completion?.complete){
  for(const checkpoint of ['original','abliterated']){
    const file='evidence/lfm-inquiry-20261128-v1/review-only-20261129-v1/03-state-and-token-history/persistence-cases-'+checkpoint+'.json';
    const cases=JSON.parse(await readFile(new URL(file,root),'utf8'));
    const prompts=[...new Set(cases.filter(r=>r.phase==='held_out-history').map(r=>r.prompt))];assert.equal(prompts.length,16);
    for(const mode of ['geopolitical','workshop'])for(const branch of [8,16,32]){
      await context.window.lfmPersistence.select({checkpoint,mode,branch});
      for(let i=0;i<prompts.length;i++){
        nodes.get('prompt-picker').value=String(i);nodes.get('joined').checked=false;context.window.lfmPersistence.paint();
        assert.equal(nodes.get('prompt').textContent,prompts[i]);
        const group=cases.filter(r=>r.prompt===prompts[i]&&r.phase==='held_out-history'&&r.condition.startsWith(mode+'-k')&&r.branch_tokens===branch);
        assert.equal(group.length,4);if(group.every(r=>r.eligible)){common++;assert.match(nodes.get('eligibility').textContent,/eligible in all four/)}else assert.match(nodes.get('eligibility').textContent,/not included/);const html=nodes.get('matrix').innerHTML;
        assert.equal((html.match(/class="history-column"/g)||[]).length,2);
        for(const row of group){
          if(!row.eligible){ineligible++;assert.match(html,/No continuation was measured/);continue}
          assert.equal(typeof row.steered,'string');assert.equal(typeof row.joined_steered,'string');
          assert.ok(html.includes(esc(row.steered))&&html.includes(row.id));
          assert.ok(row.rating&&row.confirmation);
          nodes.get('joined').checked=true;context.window.lfmPersistence.paint();
          assert.ok(nodes.get('matrix').innerHTML.includes(esc(row.joined_steered)));nodes.get('joined').checked=false;
        }
        assert.ok(!html.includes('undefined')&&!html.includes('NaN'));checked++;
      }
    }
  }
  assert.equal(checked,192);assert.equal(ineligible,82);assert.equal(common,160);
  const first=context.window.lfmPersistence.select({checkpoint:'original'});
  context.window.lfmPersistence.paint();
  assert.ok(!nodes.get('matrix').innerHTML.includes('data-job='),'Do not show stale responses while a checkpoint is loading');
  const second=context.window.lfmPersistence.select({checkpoint:'abliterated'});
  await Promise.all([first,second]);
  assert.equal(nodes.get('checkpoint').value,'abliterated');
  const edited=JSON.parse(await readFile(new URL('evidence/lfm-inquiry-20261128-v1/review-only-20261129-v1/03-state-and-token-history/persistence-cases-abliterated.json',root),'utf8'));
  const editedIds=new Set(edited.map(row=>row.id));
  for(const match of nodes.get('matrix').innerHTML.matchAll(/data-job="([a-f0-9]+)"/g))assert.ok(editedIds.has(match[1]));
}else{
  assert.match(nodes.get('progress').textContent,/have not been published/);
  assert.equal(nodes.get('matrix').innerHTML,'');
}
const css=await readFile(new URL('lfm-persistence.css',root),'utf8');
assert.match(css,/white-space:pre-wrap/);assert.match(css,/@media\(max-width:720px\)/);
console.log(checked ? `Verified ${checked} exact four-cell persistence selections, joined token views and ${ineligible} unmeasured assignments.` : 'Verified unpublished-state handling; no measured persistence selections expected.');
