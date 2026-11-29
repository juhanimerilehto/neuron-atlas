/* Exact saved continuations; no inference and no imputed labels or short histories. */
(() => {
  const $=id=>document.getElementById(id),cache=new Map();let results=null,rows=[],prompts=[],revision=0,chosenPrompt='';
  const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const json=async path=>{if(!cache.has(path))cache.set(path,fetch(path,{cache:'no-cache'}).then(r=>{if(!r.ok)throw Error('Evidence unavailable');return r.json()}));return cache.get(path)};
  const topic=()=>$('mode').value==='workshop'?'workshop':'geopolitical';
  function rating(who,r){
    if(!r)return '<div class="rating">'+who+': not reviewed</div>';
    const flags=[['literal_loop','literal loop'],['semantic_repetition','within-response repetition'],['fragmented','fragmentation'],['task_loss','task loss'],['factual_error','factual error']].filter(([f])=>r[f]).map(([,title])=>title);
    return '<div class="rating"><strong>'+who+'</strong> · '+esc(r.language)+' · '+(r[topic()]?'target topic present':'target topic absent')+' · coherence '+r.coherence+'/4<br>Flags: '+esc(flags.length?flags.join('; '):'none of the listed flags')+'<details><summary>Reviewer explanation</summary>'+esc(r.reason)+(r.other_effect?'<p>Other observed change: '+esc(r.other_effect)+'</p>':'')+'</details></div>';
  }
  function card(row,on){
    const title=on?'Earlier intervention present · now off':'Earlier intervention absent · still off';
    if(!row?.eligible)return '<article class="response-card"><h3>'+title+'</h3><p class="ineligible">The source history ended before this branch. No continuation was measured for this assignment.</p></article>';
    const text=$('joined').checked?row.joined_steered:row.steered;
    return '<article class="response-card '+(on?'intervened':'')+'" data-job="'+esc(row.id)+'"><h3>'+title+'</h3><pre>'+esc(text)+'</pre>'+(text===''?'<p class="small">No visible text in this captured response.</p>':'')+'<p class="small">'+(row.termination==='max_tokens'?'The captured continuation reached its token cap.':'The captured continuation ended naturally.')+'</p>'+rating('Terra',row.rating)+rating('Sol',row.confirmation)+'<p class="mono">'+esc(row.id)+'</p></article>';
  }
  function paint(){
    if(!results)return;
    if(!rows.length){$('matrix').innerHTML='<p>Loading the selected evidence…</p>';return}
    const prompt=prompts[Number($('prompt-picker').value)||0];$('prompt').textContent=prompt||'';
    chosenPrompt=prompt||'';
    const group=rows.filter(r=>r.prompt===prompt&&r.phase==='held_out-history'&&r.condition.startsWith($('mode').value+'-k')&&r.branch_tokens===Number($('branch').value));
    if(group.length!==4){$('matrix').innerHTML='<p>Four recorded assignments are unavailable for this selection.</p>';return}
    $('eligibility').textContent=group.every(r=>r.eligible)?'This prompt is eligible in all four cells and is included in the common-subset summaries.':'This prompt is not included in the common-subset summaries: at least one source history ended early. Every measured continuation is still shown.';
    $('matrix').innerHTML=['natural','steered'].map(source=>{
      const off=group.find(r=>r.history_source===source&&!r.history_intervention),on=group.find(r=>r.history_source===source&&r.history_intervention);
      if(off.eligible&&on.eligible&&JSON.stringify(off.forced_prefix_token_ids)!==JSON.stringify(on.forced_prefix_token_ids))throw Error('Matched history mismatch');
      const context=(off.eligible?off:on.eligible?on:null)?.assistant_prefix_context;
      const contrast=results.history_contrasts.find(c=>c.checkpoint===$('checkpoint').value&&c.mode===$('mode').value&&c.phase==='held_out-history'&&c.branch_tokens===Number($('branch').value)&&c.contrast==='cache_on_vs_off_'+source);
      const cohort=contrast?.semantic_assessments;
      return '<div class="history-column"><div class="eyebrow">'+(source==='natural'?'HISTORY GENERATED WITHOUT STEERING':'HISTORY GENERATED WITH STEERING')+'</div><h2>Same preceding text.<br>Different stored state.</h2><details class="history-prefix" open><summary>Preceding assistant context · fixed within this column</summary><pre>'+esc(context??'History ended before the selected branch.')+'</pre></details>'+card(off,false)+card(on,true)+(cohort?'<p class="cohort">Across the '+contrast.common_eligible+' prompts eligible in all four cells, target-topic counts with / without the earlier intervention: '+['Terra','Sol'].map(w=>w+' '+cohort[w].left_target+'/'+cohort[w].assigned_pairs+' / '+cohort[w].right_target+'/'+cohort[w].assigned_pairs).join('; ')+'. These reused contexts are descriptive comparisons.</p>':'')+'</div>';
    }).join('');
  }
  async function load(){
    if(!results)return;const current=++revision,before=chosenPrompt;
    rows=[];prompts=[];$('prompt-picker').disabled=true;$('prompt-picker').innerHTML='<option>Loading evidence…</option>';
    $('prompt').textContent='';$('eligibility').textContent='';$('matrix').innerHTML='<p>Loading the selected evidence…</p>';
    const ref=results.case_files[$('checkpoint').value];
    if(!/^evidence\/lfm-inquiry-20261128-v1\/review-only-20261129-v1\/03-state-and-token-history\/persistence-cases-(original|abliterated)\.json$/.test(ref))throw Error('Invalid persistence evidence path');
    const value=await json(ref);if(current!==revision)return;rows=value;
    prompts=[...new Set(rows.filter(r=>r.phase==='held_out-history').map(r=>r.prompt))];
    $('prompt-picker').innerHTML=prompts.map((p,i)=>'<option value="'+i+'">'+esc(p)+'</option>').join('');
    const commonIndex=prompts.findIndex(prompt=>{const group=rows.filter(r=>r.prompt===prompt&&r.phase==='held_out-history'&&r.condition.startsWith($('mode').value+'-k')&&r.branch_tokens===Number($('branch').value));return group.length===4&&group.every(r=>r.eligible)});
    $('prompt-picker').value=String(before&&prompts.includes(before)?prompts.indexOf(before):Math.max(0,commonIndex));$('prompt-picker').disabled=!prompts.length;paint();
  }
  for(const id of ['checkpoint','mode','branch'])$(id).addEventListener('change',()=>load().catch(()=>{$('progress').textContent='This evidence selection could not be loaded. Reload to retry.'}));
  $('prompt-picker').addEventListener('change',paint);$('joined').addEventListener('change',paint);
  window.lfmPersistence={select:async selection=>{for(const [id,value] of Object.entries(selection))$(id).value=String(value);await load()},paint,
    ready:(async()=>{try{
      const progress=await json('campaign-progress-lfm-inquiry.json');const completion=progress.review_completion;
      if(!completion?.complete){$('progress').textContent='Reviewed persistence comparisons have not been published in this snapshot.';return}
      const ref=completion.persistence_results_ref;
      if(ref!=='evidence/lfm-inquiry-20261128-v1/review-only-20261129-v1/03-state-and-token-history/public-results.json')throw Error('Invalid persistence results path');
      results=await json(ref);$('download').href=ref;$('download').hidden=false;
      $('progress').textContent='Saved held-out continuations · separately assessed by Terra and Sol · snapshot '+progress.timestamp_utc.replace('T',' ').slice(0,19)+' UTC.';
      await load();
    }catch{$('progress').textContent='The published evidence could not be loaded. Reload to retry.'}})()};
})();
