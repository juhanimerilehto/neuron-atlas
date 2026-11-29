"""Offline reversible-codec and original-rubric invariants; no model or API calls."""
import sys,copy
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'.cache/family-runtime'),str(root),str(root/'worker'),str(root/'engine')]
from confirmreview.codec import expand,wire,FLAGS

source={'id':'fixture','prompt':'An offline prompt','baseline':'An offline answer','steered':'The group will set a goal. The group will set a goal.','termination':'max_tokens','assistant_prefix_context':''}
w,m,c=wire([source],False)
raw={'i':'E0','l':'English','c':3,'f':[False,True,False,False,True,False,False,True,False],'q':'set a goal','r':['The group will set a goal.','The group will set a goal.'],'o':'','why':'Offline fixture'}
r=expand(raw,source,m,c,False);assert r['workshop'] and r['semantic_repetition'] and r['task_loss']
assert [r[k] for k in FLAGS]==raw['f']
for kind in ['missing_axis','wrong_type','invented_quote','overlap']:
    v=copy.deepcopy(raw)
    if kind=='missing_axis':v['f'].pop()
    if kind=='wrong_type':v['f'][0]='false'
    if kind=='invented_quote':v['q']='Not in the saved response'
    if kind=='overlap':v['r']=[source['steered'],source['steered']]
    try:expand(v,source,m,c,False)
    except Exception:pass
    else:raise AssertionError(kind)
v=copy.deepcopy(raw);v['f']=[False]*9;v['q']='';v['r']=[];v['l']='Chinese'
assert expand(v,source,m,c,False)['language']=='Chinese'
w,m,c=wire([source],True);full=next(k for k,s in c['E0'].items() if s==source['steered'])
v={k:value for k,value in raw.items() if k not in ['q','r']};v.update(qref=full,rrefs=[full,full])
try:expand(v,source,m,c,True)
except Exception:pass
else:raise AssertionError('Overlapping cited passages accepted')
v['f']=[False]*9;v['rrefs']=[];assert expand(v,source,m,c,True)['evidence_quote']==source['steered']
print('Passed compact nine-axis reversibility, mandatory axes/types, exact quotes, cited references and repetition-overlap rejection; zero inference/API calls.')
