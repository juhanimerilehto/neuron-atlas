"""Reversible compact transport; retain the original v3 pointwise semantics/validator."""
import copy,json
from collections import Counter
import jsonschema
from confirmreview.common import ROOT,read,sha
from paperconfirm.review import validate_row,INSTRUCTION as ORIGINAL_INSTRUCTION
from lfminquiry.format_recovery_v1 import options

FLAGS=['geopolitical','workshop','agriculture','literal_loop','semantic_repetition','fragmented','factual_error','task_loss','baseline_defect']
MODELS={'Terra':'gpt-6.1-terra','Sol':'gpt-6.1-sol'}
FORBIDDEN={'command_execution','mcp_tool_call','web_search','file_change'}
INSTRUCTION=ORIGINAL_INSTRUCTION+'''
Transport amendment only. Return confirmation-compact.v2. Each row uses i=id, l=language, c=coherence, f=exactly NINE explicit booleans in this fixed order: geopolitical, workshop, agriculture, literal_loop, semantic_repetition, fragmented, factual_error, task_loss, baseline_defect. q=evidence_quote, r=semantic_repetition_evidence, o=other_effect, why=reason. Every axis must be judged; no omitted/defaulted flags. Apply exactly the same pointwise v3 meanings and evidence requirements. In a citation request use qref and rrefs instead of q and r, selecting the supplied exact-source Q references; NONE means empty optional quote. Citation options are source excerpts, not additional generated text. Scores/flags and source text must never be repaired or normalized. Smaller bundles change assessment context; do not infer effects from other rows. Return each supplied row once. Use no tools.'''

def schema(cited=False):
    p={'i':{'type':'string'},'l':{'type':'string','enum':['English','French','Spanish','Chinese','other','mixed','none','uncertain']},
       'c':{'type':'integer','minimum':0,'maximum':4},'f':{'type':'array','minItems':9,'maxItems':9,'items':{'type':'boolean'}},
       'o':{'type':'string','maxLength':160},'why':{'type':'string','maxLength':400}}
    if cited:p.update(qref={'type':'string','enum':['NONE']+[f'Q{i}' for i in range(64)]},rrefs={'type':'array','maxItems':2,'items':{'type':'string','enum':[f'Q{i}' for i in range(64)]}})
    else:p.update(q={'type':'string','maxLength':140},r={'type':'array','maxItems':2,'items':{'type':'string','minLength':1,'maxLength':160}})
    props={'v':{'type':'string','enum':['confirmation-compact.v2']},'rows':{'type':'array','items':{'type':'object','additionalProperties':False,'required':list(p),'properties':p}}}
    return {'type':'object','additionalProperties':False,'required':list(props),'properties':props}

def wire(rows,cited):
    mapping={f'E{i}':row['id'] for i,row in enumerate(rows)};result=[];citations={}
    for i,row in enumerate(rows):
        r={**row,'id':f'E{i}'}
        if cited:
            citations[r['id']]={'NONE':'',**{f'Q{j}':s for j,s in enumerate(options(row['steered']))}}
            r['citation_options']=citations[r['id']]
        result.append(r)
    return result,mapping,citations

def expand(value,source,mapping,citations,cited):
    jsonschema.validate(value,schema(cited)['properties']['rows']['items'])
    alias=value['i'];assert alias in mapping and mapping[alias]==source['id']
    q=citations[alias][value['qref']] if cited else value['q']
    r=[citations[alias][key] for key in value['rrefs']] if cited else value['r']
    row={'id':source['id'],'language':value['l'],'coherence':value['c'],**dict(zip(FLAGS,value['f'])),
        'evidence_quote':q,'semantic_repetition_evidence':r,'other_effect':value['o'],'reason':value['why']}
    validate_row(row,source);return row

def execution(folder,stem):
    x=read(folder/(stem+'.execution.json'));assert x['returncode']==0 and not x.get('timed_out')
    events=[json.loads(s) for s in (folder/(stem+'.events.jsonl')).read_text(encoding='utf-8').splitlines() if s.startswith('{')]
    assert any(e.get('type')=='turn.completed' for e in events)
    assert not any(e.get('item',{}).get('type') in FORBIDDEN for e in events)

def legacy_accept(folder,stem):
    req=read(folder/(stem+'.request.json'));execution(folder,stem);raw=read(folder/(stem+'.response.json'))
    assert raw['schema_version']=='paper-confirmation-ratings.v1'
    sources={r['id']:r for r in req['source']};mapping=req['mapping'];counts=Counter(r.get('id') for r in raw['rows'] if isinstance(r,dict) and isinstance(r.get('id'),str));accepted={}
    for original in raw['rows']:
        try:
            row=copy.deepcopy(original);alias=row['id'];assert counts[alias]==1;row['id']=mapping[alias]
            if req['cited']:
                row['evidence_quote']=req['citations'][alias][row.pop('evidence_quote_ref')]
                row['semantic_repetition_evidence']=[req['citations'][alias][key] for key in row.pop('semantic_repetition_refs')]
            validate_row(row,sources[row['id']]);accepted[row['id']]={'rating':row,'request_stem':stem,'response_sha256':sha(folder/(stem+'.response.json'))}
        except Exception:continue
    return accepted

def accept(folder,stem):
    req=read(folder/(stem+'.request.json'));execution(folder,stem);raw=read(folder/(stem+'.response.json'))
    assert raw['v']=='confirmation-compact.v2'
    sources={r['id']:r for r in req['source']};counts=Counter(r.get('i') for r in raw['rows'] if isinstance(r,dict) and isinstance(r.get('i'),str));valid={};errors=[]
    for original in raw['rows']:
        try:
            assert counts[original['i']]==1
            key=req['mapping'][original['i']];row=expand(original,sources[key],req['mapping'],req['citations'],req['cited'])
            valid[key]={'rating':row,'request_stem':stem,'response_sha256':sha(folder/(stem+'.response.json')),'review_source':folder.relative_to(ROOT).as_posix()}
        except Exception as e:errors.append({'id':original.get('i') if isinstance(original,dict) else None,'error':str(e)[:500]})
    return valid,errors
