(() => {
  const text = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  fetch('campaign-progress-confirmation.json', {cache:'no-cache'}).then(r => {if (!r.ok) throw Error(); return r.json();}).then(p => {
    const host = document.querySelector('#coveragePanel'); if (!host) return;
    const panel = document.createElement('section'); panel.className = 'campaign-progress';
    const label = p.assessment_complete ? 'Measured and assessed' : p.completed_jobs === p.assigned_jobs ? 'Semantic assessment in progress' : 'Confirmation study in progress';
    panel.innerHTML = `<div class="coverage-title"><span class="eyebrow">TIMING · STORED STATE · ARCHITECTURE REPLICATION</span><span>${label}</span></div><h3>What remains when steering stops?</h3><p>Fresh ordinary prompts test fixed LFM modes and Qwen language switching, with random-direction cache controls and stored-state restoration.</p><div class="coverage-metrics"><span>Saved assignments <b>${Number(p.completed_jobs).toLocaleString()} / ${Number(p.assigned_jobs).toLocaleString()}</b></span>${Object.entries(p.reviews).map(([who,r])=>`<span>${text(who)} assessments <b>${Number(r.accepted).toLocaleString()} / ${Number(r.assigned).toLocaleString()}</b></span>`).join('')}</div><p><a href="confirmation.html">Explore the confirmation evidence ↗</a> · <a href="https://github.com/juhanimerilehto/neuron-atlas/blob/main/docs/paper-steering-carryover-draft.md">Working paper ↗</a> · <a href="https://github.com/juhanimerilehto/neuron-atlas/blob/main/docs/steering-confirmation-20261129-v1.md">Protocol and limitations ↗</a></p><p class="tiny">Model reviewers provide fallible annotations. Human assessment is ${text(p.human_assessment_status.replaceAll('_',' '))}. Static snapshot ${text(p.timestamp_utc.slice(0,19).replace('T',' '))} UTC.</p>`;
    host.insertAdjacentElement('afterend',panel);
  }).catch(() => {});
})();
