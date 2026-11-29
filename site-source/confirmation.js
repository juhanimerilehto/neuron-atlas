(() => {
  const $ = id => document.getElementById(id), esc = s => String(s ?? '').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const root = 'evidence/steering-confirmation-20261129-v1/'; let cases=[],outcome=null;
  const get = async ref => {const r=await fetch(ref,{cache:'no-cache'});if(!r.ok)throw Error(`Evidence unavailable (${r.status})`);return r.json();};
  function modes(){
    const cp=$('checkpoint').value;
    const values=[...new Set(cases.filter(r=>r.checkpoint===cp&&r.config.type==='history').map(r=>r.config.mode))];
    $('mode').innerHTML=values.map(m=>`<option value="${esc(m)}">${esc(m)}</option>`).join('');
    if(values.includes('workshop'))$('mode').value='workshop';prompts();
  }
  function prompts(){
    const old=$('prompt-picker').value,cp=$('checkpoint').value,mode=$('mode').value,k=Number($('branch').value);
    const values=[...new Set(cases.filter(r=>r.checkpoint===cp&&r.config.mode===mode&&r.config.type==='history'&&r.config.history_source==='natural'&&r.config.branch_tokens===k).map(r=>r.config.prompt))];
    $('prompt-picker').innerHTML=values.map(p=>`<option value="${esc(p)}">${esc(p)}</option>`).join('');
    if(values.includes(old))$('prompt-picker').value=old;$('prompt-picker').disabled=!values.length;render();
  }
  function render(){
    const cp=$('checkpoint').value,mode=$('mode').value,k=Number($('branch').value),prompt=$('prompt-picker').value;
    $('prompt').textContent=prompt;
    const rows=cases.filter(r=>r.checkpoint===cp&&r.config.mode===mode&&r.config.type==='history'&&r.config.history_source==='natural'&&r.config.branch_tokens===k&&r.config.prompt===prompt);
    const off=rows.find(r=>r.config.setting.endsWith('-off'));
    $('prefix').textContent=off?.result.eligible ? 'Fixed preceding assistant text: '+off.result.assistant_prefix_context : 'The saved natural history ended before this branch; these assignments have no measured suffix.';
    const labels={off:'Untouched state',coordinate:'Coordinate intervention',random0:'Random direction 1',random1:'Random direction 2',restore_all:'Full state restored',restore_attention:'Attention state restored',restore_convolution:'Convolution state restored'};
    $('matrix').innerHTML=Object.entries(labels).map(([arm,title])=>{
      const row=rows.find(r=>r.config.setting===`${mode}-k${k}-natural-${arm}`);if(!row)return '';
      const v=row.result;
      if(v.eligible&&off?.result.eligible&&JSON.stringify(v.forced_prefix_token_ids)!==JSON.stringify(off.result.forced_prefix_token_ids))throw Error('Fixed-prefix mismatch');
      const ratings=['Terra','Sol'].map(w=>{const r=row.ratings?.[w]?.rating;return r ? `<p class="small"><b>${w}</b>: ${esc(r.language)} · coherence ${r.coherence}/4 · task loss ${r.task_loss?'yes':'no'} · repetition ${r.semantic_repetition?'yes':'no'}<br>${esc(r.reason)}</p>`:`<p class="small">${w}: not assessed</p>`;}).join('');
      return `<article class="panel"><div class="panel-title"><h2>${title}</h2><span class="pill">${v.eligible?'MEASURED':'UNMEASURED'}</span></div>${v.eligible?`<pre style="white-space:pre-wrap;overflow-wrap:anywhere;font:inherit">${esc(v.text)||'(No visible suffix)'}</pre>${ratings}<details><summary>Complete joined response</summary><pre style="white-space:pre-wrap;overflow-wrap:anywhere;font:inherit">${esc(v.joined_text)}</pre></details>`:`<p>${esc(v.reason)}</p>`}</article>`;
    }).join('');
    const primary=outcome.primary_k8_natural_history.filter(r=>r.checkpoint===cp&&r.mode===mode);
    $('rates').innerHTML=k===8?`<h2>All eligible primary prompt pairs</h2><p class="small">Clean target means the selected topic/language, coherence ≥3, and no looping, within-response repetition or substantial fragmentation. It does not require task preservation or factual correctness. These counts concern this checkpoint and mode only.</p><table><thead><tr><th>Comparison</th><th>Terra: coordinate / comparison</th><th>Sol: coordinate / comparison</th></tr></thead><tbody>${primary.map(r=>`<tr><td>${esc(r.comparator)}</td>${['Terra','Sol'].map(w=>`<td>${r[w].coordinate_clean}/${r[w].reviewed_pairs} / ${r[w].comparison_clean}/${r[w].reviewed_pairs}</td>`).join('')}</tr>`).join('')}</tbody></table>`:'<h2>Secondary branch</h2><p>Branch32 is a separate fixed secondary comparison. The download retains every profile and denominator.</p>';
  }
  get('campaign-progress-confirmation.json').then(async p=>{
    $('progress').textContent=`${p.completed_jobs.toLocaleString()} / ${p.assigned_jobs.toLocaleString()} assignments saved. ${p.assessment_complete?'Planned model assessments complete.':'Model assessment is in progress; unknown judgments are not zero effects.'} ${p.public_selection_ref?'The cards publish the same two ordinary prompts across conditions; aggregate tables cover the full study. The complete response corpus remains in the local audit archive. ':''}Human assessment is pending.`;
    if(!p.outcomes_ref){$('matrix').innerHTML='<article class="panel"><h2>Measurements in progress</h2><p>The registered study is running. Reviewed cases will appear after evidence reconciliation.</p></article>';return;}
    if(p.outcomes_ref!==root+'outcomes.json')throw Error('Unexpected evidence path');
    [cases,outcome]=await Promise.all([get(root+'cases.json'),get(p.outcomes_ref)]);
    $('checkpoint').innerHTML=[...new Set(cases.map(r=>r.checkpoint))].map(cp=>`<option value="${esc(cp)}">${esc(cp)}</option>`).join('');
    $('download').href=root+'cases.json';$('download').hidden=false;
    $('checkpoint').addEventListener('change',modes);$('mode').addEventListener('change',prompts);$('branch').addEventListener('change',prompts);$('prompt-picker').addEventListener('change',render);modes();
  }).catch(e=>{$('progress').textContent='Could not load the published evidence: '+e.message;});
})();
