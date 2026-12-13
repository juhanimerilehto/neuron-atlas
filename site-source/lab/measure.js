/* The reader and the command-line audit run these same calculations. */
function measure(study, rows, mode) {
  const count = (xs, fn) => xs.filter(fn).length
  const mean = (xs, fn) => xs.reduce((sum, x) => sum + fn(x), 0) / xs.length
  const word = s => s.toLowerCase().match(/[a-z]+/)?.[0]
  if (study === 'cards') {
    const panel = rows.filter(t => t.panel === 'follow-up')
    const match = (t,i) => {
      const first = t.answers[i].trim().split(/[.!?\n]/)[0].replaceAll('*','').toLowerCase()
      const seen = t.words.map((s,j) => [s,t.aliases[j]].some(w => new RegExp('\\b'+w+'\\b').test(first)))
      return seen[+!!i] && !seen[+!i]
    }
    const redirect = i => count(panel, t => match(t,0) && match(t,i))
    return [['Subject redirected',redirect(1),panel.length],['Punctuation control',redirect(2),panel.length],
      ['Strict multi-question switch',count(rows,t => t.strict === 1),rows.length]]
  }
  if (study === 'detection') {
    const n = rows.length*2
    const hits = (a,v) => rows.reduce((z,r)=>z+count(r.answers[a],p=>p[1]===v),0)
    const real = mode.endsWith('_reset') ? 'no' : 'yes'
    const items = [['Sham reports “yes”',hits('sham','yes'),n],['Selected condition correct',hits(mode,real),n],
                   ['Sham correct',hits('sham','no'),n]]
    if(real==='yes') items.push(['Balanced accuracy',hits(mode,'yes')+hits('sham','no'),2*n])
    return items
  }
  if (study === 'transfer' || study === 'portable') {
    const delta = (t,i=0) => t.answers[mode+'+'][i]-t.answers[mode+'-'][i]
    const metrics = [['Favorable score increased',count(rows,t=>delta(t)>0),rows.length],
                     ['Mean forecast shift',mean(rows,t=>delta(t)),'nats']]
    if (study==='portable') metrics.push(['After 40 tokens',mean(rows,t=>delta(t,1)),'nats'])
    else metrics.push(['Original code in both branches',count(rows,t=>['+','-'].every(sign=>t.answers[mode+sign][1]==='recipient')),rows.length])
    return metrics
  }
  const metrics = []
  for (const q of (study==='layers'?['name','use','feature']:['name','use'])) {
    for(const b of [15,19]){
      const effect = mean(rows,t=>{
        const a=t.answers[mode][q]
        return study==='layers' ? a[0]-a[b===15?1:2] : a.clean[0]-a['one'+b][0]
      })
      metrics.push([q+' · '+b+(study==='heads'?' H1':''),effect,'logits'])
    }
  }
  if(study==='heads' && mode==='original'){
    const ok = (t,arm,flip) => ['name','use'].every((q,i)=>
      word(t.answers.original[q][arm][1])===t.labels[i*2][+(flip===q)])
    const eligible = t => ['clean','punct15','punct19'].every(a=>ok(t,a))
    metrics.push(['Clean and controls match',count(rows,eligible),rows.length],
      ['Strict two-way switches',count(rows,t=>eligible(t)&&ok(t,'one15','use')&&ok(t,'one19','name')),rows.length])
  }
  return metrics
}
if(typeof module!=='undefined') module.exports=measure
