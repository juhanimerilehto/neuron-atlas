// Run with Node 20+. This audit reads only the checked-in evidence.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {createRequire} from 'node:module'
const measure=createRequire(import.meta.url)('../site-source/lab/measure.js')
const base=new URL('../site-source/lab/',import.meta.url)
const read=f=>readFileSync(new URL(f,base),'utf8')
const digests={
  cards:'1801b460817c5ba8744c37450e590453919eb284be62944202d8cd6eb441059a',
  detection:'1bb8cb9c26b1395c07843eb0ca32f8119ec058087b43c9a2128c92ae14c9e71b',
  heads:'072c222253788c8061dca0ce00d0f21bedfc2dbfd1158e777318a7470a4d0bcf',
  layers:'f20f15a276b2ddde0276ed4aa659186727b6fe1b637a9248f6012877eceec82a',
  portable:'fd1d8dc894706d6c22a51e85cf18773671b9c48119ad29b7f8f8a699ee019a22',
  transfer:'f1562c48d10cfecdabba24959dd9c933e3f9651d56b6d1be2a58ee962b9ad9a9'
}
const expected={
  cards:{all:[[32,0,5],[30,0,0]]},
  detection:{geo_cache:[[24,26,1,27],[14,16,12,28]],workshop_cache:[[24,31,1,32],[14,20,12,32]]},
  heads:{original:[[1.761,7.954,7.670,.229,12,0],[2.438,7.271,6.443,.486,9,0]],common:[[2.355,7.162,2.356,.288],[1.719,8.001,1.916,.660]]},
  layers:{original:[[3.503,11.750,6.892,.369,3.127,.902],[3.010,11.714,6.171,.687,2.671,1.427]],common:[[4.637,10.803,1.653,.398,2.152,1.188],[2.415,12.769,1.391,.877,.660,2.545]]},
  transfer:{R:[[24,1.130,24],[24,.302,24]],KV:[[20,.247,0],[23,.108,0]],C:[[17,.027,24],[6,-.011,24]],restoreR:[[13,-.003,24],[12,0,24]]},
  portable:{literal_projected:[[24,.571,.271],[24,.459,.117]],literal_compact:[[24,.597,.261],[24,.476,.108]],inferred_projected:[[22,.058,.010],[16,.031,.020]],inferred_compact:[[18,.057,.020],[19,.034,.012]]}
}
assert(read('../index.html').includes('href="lab/index.html"'))
for(const [study,sha] of Object.entries(digests)){
  const content=read(study+'.json')
  assert.equal(createHash('sha256').update(content).digest('hex'),sha)
  assert(read('index.html').includes('href="'+study+'.html"'))
  const page=read(study+'.html')
  assert(page.includes('data-study="'+study+'"')&&page.includes('href="'+study+'.json"'))
  for(const [,asset] of page.matchAll(/(?:src|href)="([^"#]+)"/g))if(!asset.startsWith('https:'))read(asset)
  const {trials}=JSON.parse(content)
  const keys=study==='detection'?['lfm-original','lfm-abliterated']:['q2','post']
  keys.forEach((key,i)=>{
    const rows=trials[key]
    assert.equal(rows.length,({transfer:24,portable:24,detection:16})[study]||48)
    assert.equal(new Set(rows.map(t=>[t.pair,t.direction].join('/'))).size,rows.length)
    if(study==='cards'){
      assert.equal(rows.filter(t=>t.panel==='follow-up').length,36)
      for(const t of rows)assert.equal(+t.checks.flat().every(Boolean),t.strict)
    }
    if(study==='transfer')for(const t of rows)for(const s of ['+','-'])assert.equal(t.answers['KV'+s][1],'donor')
    if(study==='detection')for(const arm of ['geo_cache','workshop_cache','geo_weight','workshop_weight','geo_random'])
      assert(measure(study,rows,arm).at(-1)[1]<=32)
    for(const [mode,goal] of Object.entries(expected[study])){
      const stats=measure(study,rows,mode)
      assert.deepEqual(stats.map(x=>+x[1].toFixed(3)),goal[i])
      console.log(study,key,mode,stats.map(([n,v,u])=>n+' '+(typeof u==='number'?v+'/'+u:v.toFixed(3)+' '+u)).join(' | '))
    }
  })
}
console.log('All six Surgery Lab datasets verified.')
