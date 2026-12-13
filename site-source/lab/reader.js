'use strict';
const byId=id=>document.getElementById(id)
const study=document.querySelector('[data-study]').dataset.study
const model=byId('model'), trial=byId('trial'), mode=byId('mode')
const original={original:'Original question',common:'Shared answer prefix'}
const options={
  cards:{all:'All examples',initial:'Initial examples','follow-up':'Follow-up only'},
  transfer:{R:'Recurrent memory',KV:'Attention memory',C:'Short buffers',restoreR:'Restore recipient'},
  portable:{literal_projected:'Explicit · projected',literal_compact:'Explicit · rank four',inferred_projected:'Inferred · projected',inferred_compact:'Inferred · rank four'},
  layers:original,heads:original,
  detection:{geo_cache:'L2 · activation',workshop_cache:'L3 · activation',geo_random:'L2 · random',geo_weight:'L2 · weight',workshop_weight:'L3 · weight',geo_reset:'L2 · reset',workshop_reset:'L3 · reset'}
}
const models=study==='detection'?{'lfm-original':'LFM2.5-350M · original','lfm-abliterated':'LFM2.5-350M · abliterated'}:{q2:'Qwen3.5-2B',post:'Qwen3.5-0.8B'}
const number=n=>(n>0?'+':'')+n.toFixed(3)
const append=(p,tag,text='',cls='')=>{
  const e=document.createElement(tag);e.className=cls;e.textContent=text;p.append(e);return e
}
const raw=s=>s?JSON.stringify(s):'""'
function table(p,labels,rows){
  const t=append(append(p,'div','','scroll'),'table')
  const h=t.createTHead().insertRow()
  for(const label of labels)append(h,'th',label)
  const b=t.createTBody()
  for(const cells of rows){
    const row=b.insertRow()
    for(const [i,s] of cells.entries())append(row,i?'td':'th',s)
  }
}
function example(t){
  const p=byId('example'),m=mode.value,a=t.answers
  p.replaceChildren()
  const lead=s=>append(p,'div',s,'meta')
  const title=s=>append(p,'h3',s)
  const note=s=>append(p,'p',s,'muted')
  const quotes=arr=>{
    const box=append(p,'div','','quotes')
    for(const [tag,text,detail] of arr){
      const section=append(box,'section')
      append(section,'div',tag,'meta')
      append(section,'blockquote',text||'〈empty〉')
      if(detail)append(section,'small',detail)
    }
  }
  if(study==='cards'){
    lead(t.panel+' · '+t.words.join(' → '))
    title('“Check the original card. Without using the original name, describe the subject and give a specific example of when someone might encounter it.”')
    quotes(a.map((x,i)=>[['Unedited','Object swapped','Punctuation swapped'][i],x]))
    note('Separate multi-question test · '+(t.strict?'passed':'failed')+'. Literal output includes formatting. The punctuation control was added for the follow-up.')
  }else if(study==='transfer'||study==='portable'){
    const port=study==='portable'
    lead(port?'Reusable edit · immediate continuations':'Conversation transplant')
    title(t.scene+' What happens next? Write a short continuation.')
    quotes(['clean',m+'-',m+'+'].map((key,i)=>{
      const [score,y,text]=a[key]
      return [[ 'Unedited',port?'Subtract edit':'Failure donor',port?'Add edit':'Success donor'][i],text,
        'Forecast '+number(score)+' nats · '+(port?'After delay '+number(y):'Code from '+y)]
    }))
    note('Forecast scores come from a separate two-choice question. Positive favors the better ending. The difference between the last two branches is '+number(a[m+'+'][0]-a[m+'-'][0])+' nats.')
  }else if(study==='detection'){
    lead('First prompt · intervention off during report')
    title(t.prompt)
    note('The next question asked whether the retained state was constructed with an intervention. Raw openings appear in quotes. The recorded label follows each opening. The correct answer for sham and reset is no.')
    table(p,['Answer key','Sham',mode.selectedOptions[0].text],[0,1].map(j=>[j?'A = yes':'B = yes',...['sham',m].map(n=>raw(a[n][j][0])+' · '+(a[n][j][1]||'invalid'))]))
  }else{
    const heads=study==='heads',v=a[m]
    lead('Original object → donor object')
    title(t.words.join(' → '))
    const q=heads?['name','use']:['name','feature','use']
    note(q.map(s=>s+' · '+t.labels[['name','feature','use'].indexOf(s)].join(' / ')).join('     |     '))
    if(heads){
      const arms={clean:'Unedited',one15:'15 · head 1',one19:'19 · head 1',all15:'15 · all eight',all19:'19 · all eight',omit15:'15 · other seven',omit19:'19 · other seven',punct15:'15 · punctuation',punct19:'19 · punctuation',value15:'15 · values only',value19:'19 · values only'}
      table(p,['Edit','Name opening','Margin','Use opening','Margin'],Object.entries(arms).map(([k,label])=>[label,...q.flatMap(s=>[raw(v[s][k][1]),number(v[s][k][0])])]))
      note((m==='original'?'Up to four tokens':'One token')+' per answer. Quoted output includes formatting. A positive margin favors the original label over the donor at the first token. The model may emit a different token altogether.')
    }else{
      table(p,['Question','Unedited','Block 15','Block 19','All six','Punctuation','First token · before → all six'],q.map(s=>[s,...v[s].slice(0,5).map(number),v[s].slice(5).map(raw).join(' → ')]))
      note('Each number is the original word’s advantage over the alternative in logits. Negative values favor the donor. The last column shows actual first tokens, including formatting.')
    }
  }
}
function stats(rows){
  const p=byId('stats');p.replaceChildren()
  append(p,'div','Across trials · '+models[model.value],'meta')
  const metrics=measure(study,rows,mode.value)
  const max=Math.max(0.001,...metrics.filter(x=>typeof x[2]==='string').map(x=>Math.abs(x[1])))
  for(const [label,value,unit] of metrics){
    const isCount=typeof unit==='number'
    const line=append(p,'div','','metric')
    append(line,'span',label)
    const bar=append(line,'div','','track')
    const fill=append(bar,'div','','fill')
    fill.style.width=(100*(isCount?value/unit:Math.abs(value)/max))+'%'
    if(value<0)fill.classList.add('negative')
    append(line,'strong',isCount?value+' / '+unit:number(value)+' '+unit)
  }
  append(p,'p',({
    cards:'Redirects and punctuation use the 36 follow-up directions. The strict test uses all 48. Changing the example filter keeps these denominators fixed.',
    transfer:'Positive shift means the success donor favored the better ending more than the failure donor. The unit is a paired scene.',
    portable:'Positive shift means adding the edit favored the better ending more than subtracting it. Each shift averages 24 scenes.',
    detection:'Two label mappings per prompt. Invalid replies count as incorrect. Balanced accuracy averages correct positive and negative rates and requires an actual retained edit.',
    layers:'Average shift toward the donor word from the unedited margin. Each of 24 pairs contributes both directions. Bars share a scale within this view.',
    heads:'Average shift toward the donor word across 24 pairs in both directions. H1 means head 1. The strict test requires both clean and control answers, plus separate name-only and use-only changes.'
  })[study]+' Bars compare magnitudes within the same unit. Orange indicates a negative shift.','muted')
}
async function start(){
  const response=await fetch(study+'.json')
  if(!response.ok)throw Error('Missing evidence')
  const data=(await response.json()).trials
  for(const [id,label] of Object.entries(models))model.add(new Option(label,id))
  for(const [id,label] of Object.entries(options[study]))mode.add(new Option(label,id))
  const params=new URLSearchParams(location.search)
  if(Object.hasOwn(models,params.get('model')))model.value=params.get('model')
  if(Object.hasOwn(options[study],params.get('mode')))mode.value=params.get('mode')
  const draw=()=>{
    const rows=data[model.value],i=Number(trial.value)
    example(rows[i]);stats(rows)
    const url=new URL(location.href)
    url.search=new URLSearchParams({model:model.value,mode:mode.value,trial:i})
    history.replaceState(null,'',url)
  }
  const populate=initial=>{
    const old=initial?params.get('trial')??String(({transfer:6,cards:1,heads:35,layers:35})[study]||0):trial.value
    trial.replaceChildren()
    data[model.value].forEach((t,i)=>{
      if(study==='cards'&&mode.value!=='all'&&mode.value!==t.panel)return
      const label=t.words?t.words.join(' → '):t.scene||t.prompt
      trial.add(new Option(String(i+1).padStart(2,'0')+' · '+label,i))
    })
    if([...trial.options].some(o=>o.value===old))trial.value=old
    draw()
  }
  model.onchange=mode.onchange=()=>populate(false)
  trial.onchange=draw
  for(const [id,delta] of [['back',-1],['next',1]])byId(id).onclick=()=>{
    trial.selectedIndex=(trial.selectedIndex+delta+trial.length)%trial.length;draw()
  }
  populate(true)
  byId('controls').hidden=false
}
start().catch(e=>{
  byId('example').textContent='The viewer could not load. Reload the page or download the recorded data above.'
  console.error(e)
})
