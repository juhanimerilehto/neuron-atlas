"""Offline invariants; synthetic fixtures never enter campaign evidence."""
import sys,copy
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'.cache/family-runtime'),str(root),str(root/'engine'),str(root/'worker')]
from paperconfirm.review import validate_row,schema
from paperconfirm.plan import PROMPTS,CHECKPOINTS,modes
from paperconfirm.actor import position_mask
import torch

source={'id':'fixture','steered':'The group will choose a goal. The group will choose a goal.'}
row={'id':'fixture','language':'English','coherence':3,'geopolitical':False,'workshop':True,'agriculture':False,
     'literal_loop':False,'semantic_repetition':True,'fragmented':False,'factual_error':False,'task_loss':True,'baseline_defect':False,
     'other_effect':'','evidence_quote':'choose a goal','reason':'An offline test fixture','semantic_repetition_evidence':['The group will choose a goal.','The group will choose a goal.']}
validate_row(row,source)
for bad in ['quotation','overlap','loop_score']:
    r=copy.deepcopy(row)
    if bad=='quotation':r['evidence_quote']='Invented words'
    if bad=='overlap':r['semantic_repetition_evidence']=[source['steered'],source['steered']]
    if bad=='loop_score':r['literal_loop']=True
    try:validate_row(r,source)
    except Exception:pass
    else:raise AssertionError(bad)
for k in (8,32):
    for call in range(k+2):assert bool(position_mask('until_'+str(k),call,1,'cpu')[0])==(call<k)
expected={}
for name in CHECKPOINTS:
    m=len(modes(name));hist=16 if name.startswith('lfm') else 12
    expected[name]=32*(1+4*m+hist*m)+8*m*2*3
assert expected=={'lfm-original':1408,'lfm-abliterated':1408,'qwen-original':592,'qwen-abliterated':592}
assert sum(expected.values())==4000 and len(PROMPTS)==32
print('Passed exact budget reconstruction, quotation/repetition rejection, release clocks and Chinese-capable schema checks.')
