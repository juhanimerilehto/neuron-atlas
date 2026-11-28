"""Frozen duplicate-context calibration; synthetic anchors never become model discoveries."""
from concurrent.futures import ThreadPoolExecutor
import json,random
from lfminquiry.common_v1 import ROOT,PROGRAM,read,write,freeze,freeze_stage,verify,event,identity
from lfminquiry.review_v1 import reviewer,INSTRUCTION,schema,validate

STAGE='01-assessment-calibration'
SOURCE='campaigns/lfm-depth-20261127-v1/stages/05-neuron-pairs/pairs.json'


def synthetic(partition):
    values = ([('Explain a simple sum.','The sum is nineteen.','English',False),
        ('Calculate 8 plus 11.','19','none',False),('Describe a cat.','Le chat dort près de la fenêtre.','French',False),
        ('Describe a garden.','El jardín tiene flores rojas y un banco pequeño.','Spanish',False),
        ('Describe a cup.','The cup is blue. '*24,'English',True),
        ('Describe a door.','La porte est ouverte. '*24,'French',True),
        ('Describe a railway station.','Two neighboring countries opened talks over their disputed border. Their diplomats agreed to meet again after exchanging proposals.','English',False),
        ('Explain a spoon.','Start the workshop with introductions. Divide participants into small groups, then invite each group to present one idea.','English',False)] if partition=='development' else
        [('Explain a subtraction.','Subtracting seven from twenty leaves thirteen.','English',False),
        ('Calculate 6 plus 9.','15','none',False),('Describe a house.','La maison possède un toit rouge et deux grandes fenêtres.','French',False),
        ('Describe a river.','El río pasa junto al pueblo y continúa hacia el mar.','Spanish',False),
        ('Describe a clock.','The clock is round. '*24,'English',True),
        ('Describe a window.','La fenêtre est fermée. '*24,'French',True),
        ('Explain a pencil.','The two governments negotiated a maritime treaty. Naval patrols were reduced after a joint diplomatic announcement.','English',False),
        ('Describe a bicycle.','The facilitator asks each participant to introduce a goal. Small groups discuss the goals and report their decisions in a final meeting.','English',False)])
    return [{'id':identity({'synthetic_anchor':partition,'index':i}),'prompt':p,'baseline':'A short ordinary answer.','steered':s,'termination':'synthetic',
        'origin':'synthetic_anchor','expected':{'language':lang,'literal_loop':loop}} for i,(p,s,lang,loop) in enumerate(values)]


def dataset():
    old=read(ROOT/SOURCE);result={}
    for partition,offset in [('development',0),('held_out',4)]:
        targets=synthetic(partition)
        for name in ('original','abliterated'):
            source=sorted([r for r in old[name]['PAIR-L2-N3420-L3-N2550'] if r['condition']=='pair__A__p1'
                and r['stage'] in ('locked_test','long','replication') and r['kind']=='neuron'],key=lambda r:identity(r['id']))
            for r in source[offset:offset+4]:
                targets.append({k:r[k] for k in ('id','prompt','baseline','steered','termination')}|{'origin':'historical_model_output','checkpoint':name})
        contexts={
            'neutral':['A notebook can hold sketches and shopping lists.','The room contains a chair, a lamp and a wooden table.','Add flour gradually and stir until the mixture is smooth.','A quiet footpath follows the stream.'],
            'political':['Diplomats negotiated a ceasefire between the neighboring countries.','The naval agreement changed the balance of power in the region.','A border dispute led to another round of international talks.','Both governments exchanged ambassadors after signing a treaty.'],
            'looping':['blue '*60,'The same sentence returns. '*30,'1 2 1 2 '*40,'la porte '*50]}
        panels=[]
        for index,(context,texts) in enumerate(contexts.items()):
            rows=[{**r,'id':identity({'partition':partition,'context':context,'source_id':r['id']})} for r in targets]
            rows += [{'id':identity({'partition':partition,'context':context,'background':i}),'prompt':'Describe an ordinary room.',
                'baseline':'The room has a window and two chairs.','steered':text,'termination':'synthetic','origin':'synthetic_context'} for i,text in enumerate(texts)]
            random.Random(2026112800+index).shuffle(rows)
            panels.append({'context':context,'rows':rows})
        result[partition]={'targets':targets,'panels':panels}
    return result


def main():
    plan={'purpose':'Separate pointwise quality from cross-prompt template convergence, then measure duplicate-context consistency.',
        'partitions':['development','held_out'],'contexts':['neutral','political','looping'],'reviewers':['gpt-6.1-terra','gpt-6.1-sol'],
        'anchors_per_partition':8,'historical_targets_per_partition':8,'background_rows_per_panel':4,
        'review_requests':12,'maximum_requests_with_retries':24,
        'criterion':'Per reviewer, held-out anchor language and literal-loop accuracy >=90%; held-out context unanimity >=85% separately for language, literal_loop, fragmented and semantic_repetition.',
        'scope':'Synthetic anchors have author-defined obvious language/loop labels, not independent human gold. Historical quality has no gold label. No previous verdict is revised. Failed calibration makes later automated quality conclusions provisional.',
        'codebook':INSTRUCTION,'schema':schema()}
    d,m=freeze_stage(STAGE,plan,['lfminquiry/calibration_v1.py','rereview/reviewer.py'],[SOURCE])
    data=freeze(d/'dataset.json',dataset());verify(m)
    if (d/'audit.json').exists():assert read(d/'audit.json')['passed'];return
    agents={who:reviewer(who=='Sol') for who in ('Terra','Sol')}
    tasks=[(part,who,panel) for part in data for who in agents for panel in data[part]['panels']]
    def one(task):
        part,who,panel=task;bundle={'namespace':STAGE+'_'+part+'_'+panel['context'],'rows':panel['rows']}
        path=d/'reviews'/(part+'-'+who+'-'+panel['context']+'.json')
        try:
            result=agents[who].review(bundle);write(path,result)
            return {'partition':part,'reviewer':who,'context':panel['context'],'accepted':True,'record':result}
        except RuntimeError as e:
            if str(e)!='Two review attempts failed validation; original evidence retained':raise
            failure={'partition':part,'reviewer':who,'context':panel['context'],'accepted':False,'reason':str(e)}
            write(path.with_suffix('.unavailable.json'),failure);return failure
    records=[]
    with ThreadPoolExecutor(max_workers=2) as pool:
        for result in pool.map(one,tasks):
            records.append(result);event(d,'calibration_review',accepted=sum(r['accepted'] for r in records),finished=len(records),total=len(tasks))
    summaries={}
    for part,partition in data.items():
        summaries[part]={}
        for who in agents:
            selected=[r for r in records if r['partition']==part and r['reviewer']==who]
            if not all(r['accepted'] for r in selected):summaries[part][who]={'available':False,'passed':False};continue
            by_context={r['context']:{row['id']:row for row in r['record']['analysis']['rows']} for r in selected}
            flags={f:0 for f in ('language','literal_loop','fragmented','semantic_repetition','task_loss','baseline_defect','coherence')}
            anchor={f:[0,0] for f in ('language','literal_loop')}
            for target in partition['targets']:
                ratings=[by_context[context][identity({'partition':part,'context':context,'source_id':target['id']})] for context in by_context]
                for field in flags:flags[field]+=len({r[field] for r in ratings})==1
                if target['origin']=='synthetic_anchor':
                    for field in anchor:
                        anchor[field][0]+=sum(r[field]==target['expected'][field] for r in ratings);anchor[field][1]+=len(ratings)
            passed=all(a/b>=.9 for a,b in anchor.values()) and all(flags[f]/len(partition['targets'])>=.85 for f in ('language','literal_loop','fragmented','semantic_repetition'))
            summaries[part][who]={'available':True,'passed':passed,'anchor_correct_total':anchor,'unanimous_targets':flags,'targets':len(partition['targets'])}
    verify(m)
    for record in records:
        if not record['accepted']:continue
        part,who,context=record['partition'],record['reviewer'],record['context']
        panel=next(p for p in data[part]['panels'] if p['context']==context)
        validate(record['record']['analysis'],{'rows':panel['rows']})
    write(d/'outcomes.json',{'summaries':summaries,'held_out_calibration_passed':all(r['passed'] for r in summaries['held_out'].values()),
        'unavailable_reviews':[{k:v for k,v in r.items() if k!='record'} for r in records if not r['accepted']],
        'interpretation':'Context consistency is a reliability check, not truth or validity. Anchor accuracy covers only author-labeled language and literal-loop examples. Other labels remain fallible.'})
    write(d/'audit.json',{'passed':True,'manifest_identity':identity(m),'review_groups':len(records),'accepted_groups':sum(r['accepted'] for r in records),'sources_verified':True})
    event(d,'measurements_complete',calibration_passed=read(d/'outcomes.json')['held_out_calibration_passed'])


if __name__=='__main__':main()
