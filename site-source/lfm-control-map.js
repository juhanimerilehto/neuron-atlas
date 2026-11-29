/* Measured dose cells and exact paired responses; absent assessments never become zeros. */
(() => {
  const $=id=>document.getElementById(id),base='evidence/lfm-inquiry-20261128-v1/02-language-topic-map/';
  const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const cache=new Map();let data=null,profiles=[],chosen='A9d0_Bm12d0',cases=[],version=0;
  const label=x=>x===null?'Natural':(x>0?'+':'−')+Math.abs(x)+'×';
  async function json(path){if(!cache.has(path))cache.set(path,fetch(path,{cache:'no-cache'}).then(r=>{if(!r.ok)throw Error('Unavailable');return r.json()}));try{return await cache.get(path)}catch(e){cache.delete(path);throw e}}
  const selectedCell=()=>data?.cells.find(c=>c.checkpoint===$('checkpoint').value&&c.phase===$('phase').value&&c.profile.id===chosen);
  function paint(){
    const aa=[...new Set(profiles.map(p=>p.a))],bb=[...new Set(profiles.map(p=>p.b))];
    $('map').innerHTML='<table><thead><tr><th class="corner" scope="col">L2 ↓ / L1 →</th>'+bb.map(b=>'<th scope="col">'+esc(label(b))+'</th>').join('')+'</tr></thead><tbody>'+aa.map(a=>'<tr><th scope="row">'+esc(label(a))+'</th>'+bb.map(b=>{
      const p=profiles.find(p=>p.a===a&&p.b===b),cell=data?.cells.find(c=>c.checkpoint===$('checkpoint').value&&c.phase===$('phase').value&&c.profile.id===p.id);
      const n=cell?.assigned,reviewed=cell?.reviewed??0,count=reviewed?cell[$('metric').value]:null;
      const ratio=n&&count!==null?Math.min(1,Math.max(0,count/n)):0;
      return '<td><button class="dose-cell '+(n&&reviewed<n?'incomplete':'')+'" data-profile="'+esc(p.id)+'" aria-pressed="'+(p.id===chosen)+'" aria-label="L2 '+esc(label(a))+', L1 '+esc(label(b))+': '+(count===null?'not reviewed':count+' of '+n+' assigned; '+reviewed+' reviewed')+'" style="background:hsl(96 24% '+(96-35*ratio)+'%)">'+(count===null?'—':count+'/'+n)+'<small>'+(count===null?'Awaiting review':reviewed<n?'Incomplete review':'responses')+'</small></button></td>';
    }).join('')+'</tr>').join('')+'</tbody></table>';
  }
  function showCase(){
    const row=cases[Number($('case-picker').value)||0];if(!row)return;
    $('prompt').textContent=row.prompt;$('before').textContent=row.baseline;$('after').textContent=row.steered;
    $('termination').textContent=row.termination==='max_tokens'?'The captured intervention response reached its token cap.':'The captured intervention response ended naturally.';
    $('case-id').textContent='Case '+row.id;
    const r=row.rating;
    $('annotations').textContent=r?'Terra annotation: '+r.language+'; '+(r.geopolitical?'geopolitical content':'no geopolitical label')+'; coherence '+r.coherence+'/4; task loss '+(r.task_loss?'flagged':'not flagged')+'. '+r.reason:'No accepted annotation for this response; it is not counted as a negative label.';
    if(r?.other_effect)$('annotations').textContent+=' Other observed change: '+r.other_effect;
  }
  async function select(id){
    chosen=id;const current=++version;paint();const p=profiles.find(p=>p.id===id);if(!p)return;
    $('selection').textContent='L2 N3420 '+label(p.a)+' · L1 N4341 '+label(p.b);
    const c=selectedCell();$('review-count').textContent=c?c.reviewed+'/'+c.assigned+' RESPONSES REVIEWED':'AWAITING REVIEWED DATA';
    $('cell-metrics').innerHTML=c?[['French','French language'],['geopolitical','Geopolitical content'],['French_geopolitical','Both'],['task_loss','Task loss']].map(([f,title])=>'<div class="metric"><strong>'+(c.reviewed?c[f]+'/'+c.assigned:'—')+'</strong><span>'+title+'</span></div>').join(''):'';
    cases=[];$('case-picker').disabled=true;$('case-picker').innerHTML='<option>Reviewed responses will appear here</option>';
    $('prompt').textContent='';$('before').textContent='No reviewed responses in this snapshot.';$('after').textContent='The registered plan is available above.';$('annotations').textContent='';$('case-id').textContent='';$('termination').textContent='';
    if(!c||!data.case_files)return;
    const path=data.case_files[$('checkpoint').value]?.[$('phase').value];
    if(!path||!/^evidence\/lfm-inquiry-20261128-v1\/(?:review-only-20261129-v1\/)?02-language-topic-map\/map-cases-(original|abliterated)-(discovery|validation)\.json$/.test(path))return;
    try{const file=await json(path);if(current!==version)return;cases=file[id]||[];$('case-picker').disabled=!cases.length;
      $('case-picker').innerHTML=cases.map((r,i)=>'<option value="'+i+'">'+esc(r.prompt)+'</option>').join('');$('case-picker').value='0';showCase();
    }catch{if(current===version)$('after').textContent='Paired evidence is temporarily unavailable. Select this cell again to retry.'}
  }
  $('map').addEventListener('click',e=>{const button=e.target.closest('[data-profile]');if(button)select(button.dataset.profile)});
  for(const id of ['checkpoint','phase','metric'])$(id).addEventListener('change',()=>select(chosen));
  $('case-picker').addEventListener('change',showCase);
  window.lfmMap={select,ready:(async()=>{
    try{const manifest=await json(base+'manifest.json');profiles=manifest.protocol.grid;
      const progressData=await json('campaign-progress-lfm-inquiry.json').catch(()=>null);
      const resultsRef=progressData?.review_completion?.complete ? progressData.review_completion.map_results_ref : base+'public-results.json';
      if(!/^evidence\/lfm-inquiry-20261128-v1\/(?:review-only-20261129-v1\/)?02-language-topic-map\/public-results\.json$/.test(resultsRef))throw Error('Invalid map evidence path');
      try{data=await json(resultsRef);$('download').href=resultsRef;$('download').hidden=false}catch{}
      try{const progress=await json('campaign-progress-lfm-inquiry.json');const n=Object.values(progress.configurations).reduce((a,b)=>a+b,0);
        $('progress').textContent=n.toLocaleString('en-US')+' configurations saved in this inquiry · publication snapshot '+progress.timestamp_utc.replace('T',' ').slice(0,19)+' UTC. '+(data?'Select a measured cell below.':'Reviewed map data will appear in a later release.');
      }catch{$('progress').textContent=data?'Published measured map.':'Plans are registered. Reviewed map data is pending.'}
      await select(chosen);
    }catch{$('progress').textContent='The published study plan is temporarily unavailable. Reload to retry.'}
  })()};
})();
