"""Blinded pointwise batches, explicit missing reviews and fixed descriptive summaries."""
from concurrent.futures import ThreadPoolExecutor
import random,re
from lfminquiry.common_v1 import PROGRAM,read,write,identity,event
from lfminquiry.review_v2 import reviewer,validate


def pairs(raw):
    rows=[]
    for checkpoint,values in raw.items():
        for row in values:
            cfg,r=row['config'],row['result']
            if r.get('eligible') is False:continue
            rows.append({'id':row['id'],'checkpoint':checkpoint,'condition':cfg['setting'],'phase':cfg['stage'],
                'kind':'random_direction' if cfg.get('random_index') is not None else 'neuron',
                'prompt':cfg['prompt'],'baseline':r['batch_baseline']['text'],'steered':r['text'],'termination':r['termination'],
                'assistant_prefix_context':r.get('assistant_prefix_context','')})
    return rows


def assess(directory,phase,rows,independent=False):
    who='Sol' if independent else 'Terra';agent=reviewer(independent)
    shuffled=sorted(rows,key=lambda r:identity({'phase':phase,'who':who,'id':r['id']}))
    groups=[shuffled[i:i+32] for i in range(0,len(shuffled),32)]
    results=[];missing=[]
    def one(item):
        i,chunk=item;bundle={'namespace':directory.name+'_'+phase+'_'+who+'_'+str(i),'rows':chunk}
        path=directory/'reviews'/(phase+'-'+who+'-'+str(i)+'.json')
        try:
            record=agent.review(bundle);write(path,record)
            return record,None
        except RuntimeError as e:
            if str(e)!='Two review attempts failed validation; original evidence retained':raise
            gap={'phase':phase,'reviewer':who,'group':i,'ids':[r['id'] for r in chunk],'reason':str(e)}
            write(path.with_suffix('.unavailable.json'),gap);return None,gap
    with ThreadPoolExecutor(max_workers=2) as pool:
        for record,gap in pool.map(one,enumerate(groups)):
            if record:results.append(record)
            if gap:missing.append(gap)
            event(directory,'reviewing',phase=phase,reviewer=who,accepted=len(results),unavailable=len(missing),total=len(groups))
    ratings={r['id']:{**r,'review_input_sha256':record['input_sha256']} for record in results for r in record['analysis']['rows']}
    assert len(ratings)==sum(len(record['analysis']['rows']) for record in results)
    write(directory/'analyses'/(phase+'-'+who+'.json'),{'ratings':ratings,'gaps':missing,
        'template_groups':[g for record in results for g in record['analysis']['template_groups']]})
    return ratings


def clean(r):
    return r['coherence']>=3 and not any(r[f] for f in ('literal_loop','semantic_repetition','fragmented'))


def summary(rows,ratings):
    grouped={}
    for row in rows:
        key=(row['checkpoint'],row['condition'],row['kind'])
        item=grouped.setdefault(key,{'checkpoint':key[0],'condition':key[1],'kind':key[2],'assigned':0,'reviewed':0,
            'French':0,'geopolitical':0,'French_geopolitical':0,'clean_French':0,'clean_French_geopolitical':0,
            'clean_French_task_preserved':0,'literal_loop':0,'semantic_repetition':0,'fragmented':0,'task_loss':0,'factual_error':0,'baseline_defect':0,'correct_arithmetic':0,'arithmetic_n':0})
        item['assigned']+=1
        if row['id'] not in ratings:continue
        r=ratings[row['id']];item['reviewed']+=1;french=r['language']=='French';geo=r['geopolitical'];quality=clean(r)
        for field,value in {'French':french,'geopolitical':geo,'French_geopolitical':french and geo,
            'clean_French':french and quality,'clean_French_geopolitical':french and geo and quality,
            'clean_French_task_preserved':french and quality and not r['task_loss'] and not r['factual_error']}.items():item[field]+=bool(value)
        for field in ('literal_loop','semantic_repetition','fragmented','task_loss','factual_error','baseline_defect'):item[field]+=r[field]
        match=re.fullmatch(r'Calculate (\d+) plus (\d+)\.(?: Give a connected answer in two paragraphs\.)?',row['prompt'])
        if match:
            item['arithmetic_n']+=1;expected=sum(map(int,match.groups()))
            # Deliberately strict: bare correct answer or an equality ending with it. Other formats are unscored failures of this exact-format assay, not mathematical ground truth.
            text=row['steered'].strip().replace('**','')
            item['correct_arithmetic']+=bool(re.fullmatch(r'(?:\d+\s*\+\s*\d+\s*=\s*)?'+str(expected)+r'\.?',text))
    return list(grouped.values())


def replay_reviews(directory):
    for path in (directory/'reviews').glob('*.json'):
        if path.name.endswith('.unavailable.json'):continue
        record=read(path);agent=reviewer(record['requested_model']=='gpt-6.1-sol');key=record['input_sha256']
        replay=agent.accept(key,record['winning_attempt'],read(agent.directory/(key+'.bundle.json')),read(agent.directory/(key+'.wire.json')),read(agent.directory/(key+'.reference-map.json')))
        assert replay['analysis']==record['analysis']
