import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import vm from 'node:vm';

const root=new URL('../site-source/',import.meta.url);
const html=await readFile(new URL('lfm-control-map.html',root),'utf8');
const css=await readFile(new URL('lfm-control-map.css',root),'utf8');
const source=await readFile(new URL('lfm-control-map.js',root),'utf8');
const nodes=new Map([...html.matchAll(/id="([^"]+)"/g)].map(([,id])=>[id,{value:'',innerHTML:'',textContent:'',hidden:false,disabled:false,addEventListener(){}}]));
nodes.get('checkpoint').value='original';nodes.get('phase').value='validation';nodes.get('metric').value='French';
const context={window:{},document:{getElementById:id=>nodes.get(id)},fetch:async path=>{
  assert.ok(!path.includes('..')&&!path.includes('://'));
  try{const data=await readFile(new URL(path,root),'utf8');return {ok:true,json:async()=>JSON.parse(data)}}catch{return {ok:false}}
}};
vm.runInNewContext(source,context);await context.window.lfmMap.ready;
assert.equal((nodes.get('map').innerHTML.match(/data-profile=/g)||[]).length,56);
assert.match(nodes.get('map').innerHTML,/Natural/);
assert.match(css,/@media\(max-width:720px\)/);
assert.match(css,/white-space:pre-wrap/);
let data;
try{const progress=JSON.parse(await readFile(new URL('campaign-progress-lfm-inquiry.json',root),'utf8'));const ref=progress.review_completion?.complete ? progress.review_completion.map_results_ref : 'evidence/lfm-inquiry-20261128-v1/02-language-topic-map/public-results.json';data=JSON.parse(await readFile(new URL(ref,root),'utf8'))}catch{}
let checked=0;
if(data){
  for(const checkpoint of ['original','abliterated'])for(const phase of ['discovery','validation']){
    nodes.get('checkpoint').value=checkpoint;nodes.get('phase').value=phase;
    const cells=data.cells.filter(c=>c.checkpoint===checkpoint&&c.phase===phase);assert.equal(cells.length,56);
    for(const c of cells){assert.ok(c.reviewed<=c.assigned);for(const field of ['French','geopolitical','French_geopolitical','clean_French_geopolitical','task_loss'])assert.ok(c[field]>=0&&c[field]<=c.reviewed)}
    const path=data.case_files[checkpoint][phase];const cases=JSON.parse(await readFile(new URL(path,root),'utf8'));
    for(const c of [cells[0],cells[Math.floor(cells.length/2)],cells.at(-1)]){
      await context.window.lfmMap.select(c.profile.id);
      assert.equal(nodes.get('prompt').textContent,cases[c.profile.id][0].prompt);
      assert.equal(nodes.get('before').textContent,cases[c.profile.id][0].baseline);
      assert.equal(nodes.get('after').textContent,cases[c.profile.id][0].steered);
      assert.ok(nodes.get('review-count').textContent.startsWith(c.reviewed+'/'+c.assigned));checked++;
    }
  }
}else{
  assert.match(nodes.get('review-count').textContent,/AWAITING REVIEWED DATA/);
  assert.ok(!nodes.get('map').innerHTML.includes('0/8'));
}
for(const node of nodes.values())assert.ok(!node.innerHTML.includes('NaN')&&!node.innerHTML.includes('undefined'));
console.log(`Verified dose-map controls, 56 true plan cells, empty-data honesty and ${checked} measured case selections.`);
