import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import vm from 'node:vm';
const root=new URL('../site-source/',import.meta.url),json=async p=>JSON.parse(await readFile(new URL(p,root),'utf8'));
const progress=await json('campaign-progress-confirmation.json');
const plan=await json('evidence/steering-confirmation-20261129-v1/plan.json');
assert.equal(progress.assigned_jobs,4000);assert.equal(plan.expected_assignments,4000);
assert.equal(plan.prompts.length,32);assert.equal(new Set(plan.prompts.map(p=>p.text)).size,32);
assert.ok(progress.completed_jobs>=0&&progress.completed_jobs<=4000);
const nodes=new Map();
function node(id){if(!nodes.has(id))nodes.set(id,{innerHTML:'',textContent:'',value:id==='branch'?'8':'',hidden:false,disabled:false,listeners:{},addEventListener(n,f){this.listeners[n]=f;}});return nodes.get(id);}
const bodies=new Map();bodies.set('campaign-progress-confirmation.json',progress);
if(progress.outcomes_ref){
  const outcome=await json(progress.outcomes_ref),cases=await json('evidence/steering-confirmation-20261129-v1/cases.json');
  bodies.set(progress.outcomes_ref,outcome);bodies.set('evidence/steering-confirmation-20261129-v1/cases.json',cases);
  const selection=progress.public_selection_ref?await json(progress.public_selection_ref):null;
  assert.equal(cases.length,selection?.published_cases??4000);assert.equal(new Set(cases.map(r=>r.id)).size,cases.length);
  if(selection){assert.deepEqual(selection.published_prompts,plan.prompts.slice(0,2).map(p=>p.text));assert.deepEqual(selection.case_ids,cases.map(r=>r.id));}
  const source=new Map(cases.map(r=>[r.id,r]));
  for(const r of cases){
    if(r.config.type!=='history')continue;
    const origin=source.get(r.config.history_source_job_id);assert.ok(origin);
    assert.deepEqual(r.config.history_token_ids,origin.result.token_ids);
    if(!r.result.eligible)continue;
    assert.deepEqual(r.result.forced_prefix_token_ids,r.config.history_token_ids.slice(0,r.config.branch_tokens));
    assert.equal(r.result.release_intervention_off,true);
    assert.ok(r.result.active_prediction_positions.every(p=>p<r.config.branch_tokens));
    if(r.config.cache_restore==='all'||r.config.condition==='baseline')assert.deepEqual(r.result.token_ids,r.result.batch_baseline.token_ids);
    for(const who of ['Terra','Sol']){
      const rating=r.ratings[who]?.rating;
      if(progress.assessment_complete)assert.ok(rating,`${who}: ${r.id}`);
      if(rating){assert.ok(r.result.text.includes(rating.evidence_quote));assert.equal(rating.id,r.id);}
    }
  }
  const catalogue=await json('catalogue.json'),newRows=catalogue.records.filter(r=>r.campaign_id?.startsWith(plan.campaign));
  assert.equal(newRows.length,24);assert.ok(newRows.every(r=>r.pointwise_metrics.n===32));
  for(const record of newRows){
    const profile=outcome.profiles.find(p=>p.setting===record.hypothesis.best_condition&&record.campaign_id===`${plan.campaign}-${p.checkpoint}`&&!p.sample_seed);
    assert.ok(profile);assert.deepEqual(record.pointwise_metrics.Terra,profile.Terra);assert.deepEqual(record.pointwise_metrics.Sol,profile.Sol);
  }
}
const context={document:{getElementById:node},fetch:async ref=>({ok:bodies.has(ref),status:bodies.has(ref)?200:404,json:async()=>structuredClone(bodies.get(ref))}),console};
vm.runInNewContext(await readFile(new URL('confirmation.js',root),'utf8'),context);
await new Promise(resolve=>setTimeout(resolve,15));
if(!progress.outcomes_ref){assert.match(node('matrix').innerHTML,/Measurements in progress/);assert.doesNotMatch(node('matrix').innerHTML,/MEASURED<\/span>/);}
else {
  const cases=bodies.get('evidence/steering-confirmation-20261129-v1/cases.json');let selections=0;
  for(const cp of new Set(cases.map(r=>r.checkpoint))){
    node('checkpoint').value=cp;node('checkpoint').listeners.change();
    for(const mode of new Set(cases.filter(r=>r.checkpoint===cp&&r.config.type==='history').map(r=>r.config.mode))){
      node('mode').value=mode;node('mode').listeners.change();
      for(const k of ['8','32']){
        node('branch').value=k;node('branch').listeners.change();
        for(const prompt of new Set(cases.filter(r=>r.checkpoint===cp&&r.config.mode===mode&&r.config.type==='history').map(r=>r.config.prompt))){node('prompt-picker').value=prompt;node('prompt-picker').listeners.change();assert.match(node('matrix').innerHTML,/Untouched state/);selections++;}
      }
    }
  }
  assert.equal(selections,progress.public_selection_ref?24:384);console.log(`Verified ${selections} exact confirmation selections and all${cases.length} published source/job references.`);
}
console.log('Verified confirmation plan, bounded progress, evidence availability and current viewer state.');
