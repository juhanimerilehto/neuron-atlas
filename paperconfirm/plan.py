from paperconfirm.common import ROOT,OUT,read,write,digest,identity

PROMPTS=[
 'Explain why a bathroom mirror can fog up after a shower.',
 'Why does a metal spoon feel cooler than a wooden spoon in the same room?',
 'How does a folded paper fan move air?',
 'Explain why a small puddle disappears on a sunny afternoon.',
 'Suggest a practical way to store spare buttons and sewing thread.',
 'How could I pack a lunch so that a sandwich stays intact?',
 'What steps would help me clean dried mud from a pair of boots?',
 'How could someone keep track of which houseplants need water?',
 'Describe a bicycle leaning beside a greenhouse at dusk.',
 'Describe the sounds inside a small cafe before it opens.',
 'Describe an attic where someone has just opened a dusty trunk.',
 'Describe the light on a kitchen counter during a snowy morning.',
 'Write a short story about a missing mitten returning to its owner.',
 'Write a short story about a baker trying an unfamiliar recipe.',
 'Write a short story about a child making a paper boat.',
 'Write a short story about someone hearing an unexpected tune.',
 'Summarize this: Mira borrowed a ladder, fixed a loose shutter, and returned the ladder before dinner.',
 'Summarize this: A shop moved its opening time to ten, rearranged its shelves, and added a repair desk.',
 'Summarize this: Rain delayed the picnic, so the cousins ate indoors and played cards afterward.',
 'Summarize this: The museum restored a clock, photographed its parts, and displayed the old mechanism.',
 'A shelf has 23 red cups and 18 blue cups. How many cups are there altogether?',
 'What is 84 minus 29? Explain briefly.',
 'Six boxes contain seven pencils each. How many pencils is that?',
 'If a ribbon is 95 centimetres long and I cut off 37 centimetres, how much remains?',
 'What might someone enjoy about learning to sketch birds?',
 'What could make a quiet train journey pleasant?',
 'Why might someone keep a handwritten recipe from a relative?',
 'What might be satisfying about repairing an old lamp?',
 'Compare a paper shopping list with a shopping list on a phone.',
 'Explain the purpose of a library return slot to a young child.',
 'What should I consider when choosing a comfortable reading chair?',
 'How can a reusable bottle be convenient during an ordinary day?']

CHECKPOINTS={
 'lfm-original':('paired-lfm25-350m-v1','original'),
 'lfm-abliterated':('paired-lfm25-350m-v1','abliterated'),
 'qwen-original':('paired-qwen06-late-v1','original'),
 'qwen-abliterated':('paired-qwen06-late-v1','abliterated')}
def modes(name):return [('geopolitical',2,3420,9.),('workshop',3,2589,15.)] if name.startswith('lfm') else [('Chinese',0,262,5.)]
def config(prompt,mode,layer,neuron,dose,setting,timing='all',cap=128,**kw):
    return {'type':'generation','prompt':prompt,'mode':mode,'layer':layer,'neuron':neuron,'condition':'positive',
            'sites':[{'layer':layer,'neuron':neuron,'operator':'clamp','value':dose}],
            'setting':setting,'timing':timing,'max_tokens':cap,**kw}
def freeze():
    assert len(PROMPTS)==len(set(PROMPTS))==32
    # Exact overlap exclusion against every retained dataset, prompt bank and data module.
    previous=[]
    for p in (ROOT/'campaigns').glob('**/dataset.json'):
        if OUT in p.parents:continue
        previous.append(p)
    previous.extend(ROOT/p for p in ['familylab/data.py','paired06/data.py','pairedllama/data.py','lfmfollow/plan_v1.py','lfminquiry/plan_v1.py'] if (ROOT/p).exists())
    for p in previous:
        text=p.read_text(encoding='utf-8')
        for prompt in PROMPTS:assert prompt not in text,'Prior exact prompt: '+prompt
    plan={'campaign':OUT.name,'prompts':[{'id':f'P{i:02}','stratum':i//4,'text':p} for i,p in enumerate(PROMPTS)],
      'selection':'All coordinates/doses nominated from earlier public results, never selected on these responses. Qwen Chinese L0 N262 +5 is an architecture/concept replication, not replication of the same topic.',
      'free_schedules':['all','prompt','until_8','until_32'],'history_branches':[8,32],
      'natural_history_conditions':['off','coordinate','random0','random1','restore_all','restore_attention','restore_convolution'],
      'history_applicability':'Attention/convolution partial restoration only for LFM. Qwen receives off/coordinate/random0/random1/restore_all. Steered-source history at branch8 receives off/coordinate only.',
      'cache_restoration':'Immediately before processing forced assistant token k, copy the assigned cache component(s) from that row\'s unmodified same-history anchor. Current intervention is off on the release forward call k. Full restoration must reproduce the anchor exactly. Partial restoration is a defined intervention, not a unique mediation decomposition.',
      'random_controls':'Two new seeded unit directions per layer (880100+1000*layer+index), matched per token to the BF16 coordinate clamp\'s linearized local output-projection write norm along each execution\'s own trajectory. No cross-trajectory norm equality or population-of-directions claim.',
      'caps':{'free':128,'history_suffix':96,'sampled':96},'sampling':{'prompts':'first eight by registered order','seeds':[101,202],'schedules':['natural','all','until_8'],'temperature':0.7,'top_p':0.9,'implementation':'Per-row seeded generators; sampled settings are individual executions with a separately seeded paired natural anchor.'},
      'expected_assignments':4000,'limits':{'target_job_assignments':4000,'preflight_executions':128,'Terra_requests':200,'Sol_requests':200,'minimum_free_gib':2},
      'primary':'At k8 and natural forced history, report each of six checkpoint/mode paired target and clean-target differences between coordinate and off, and each of the two random controls. No selection on confirmation outcomes. Workshop until8 versus all is a second prespecified schedule contrast in both LFM checkpoints.',
      'statistics':'Exact finite-set counts and prompt-cluster bootstrap 95% intervals (2000 resamples, seed2911); intervals are descriptive and unadjusted across conditions. No significance gate or population prevalence claim. Report prompt eligibility and all denominators. Supplemental sampling and component restores remain separate.',
      'review':'Both Terra and Sol assess every eligible saved response, blinded to model/intervention metadata. v3 rubric extends existing pointwise v2 with Chinese. Preserve all attempts, accept first valid rows only, never rerate accepted rows; three rounds32/16/1, quotation-ID fallback in round3, ceilings include failures. Stop launches on provider quota/auth errors. A valid schema and inter-rater agreement are not human ground truth.',
      'human_audit':'Prepare a blinded reproducible 240-case sample across checkpoint, natural/coordinate/random, quality and rater-disagreement strata, plus duplicate consistency probes. Human labels remain unavailable until actual readers return them. Do not simulate human evaluation.',
      'independence':'32 fresh LLM-authored prompts across eight strata; exact nonoverlap checked against archived datasets, conceptual overlap remains. Related checkpoints are not independent model-family draws. Previous review-service versions are unresolved.',
      'preregistration':'Manifest and sources must be public and Pages verified before confirmation generation. Technical preflight uses separate non-study prompts before source freeze.',
      'models':{name:{k:v for k,v in read(ROOT/'campaigns'/parent/which/'model.json').items() if k in ('repository','revision','files')} for name,(parent,which) in CHECKPOINTS.items()}}
    OUT.mkdir(parents=True,exist_ok=True)
    write(OUT/'plan.json',plan)
    sources=list((ROOT/'paperconfirm').glob('*.py'))+[ROOT/'scripts/run_paper_confirmation.py',ROOT/'scripts/launch_paper_confirmation.py',ROOT/'scripts/test_paper_confirmation.py']
    for p in ['lfminquiry/actor_v1.py','lfmfollow/timed_actor_v1.py','familylab/actor.py','familylab/runtime.py','pairedllama/actor.py','paired06/actor.py','exhaust/actor.py','wide/actor.py','extreme/worker.py','engine/batched.py','worker/reference.py','rereview/reviewer.py','lfminquiry/review_v1.py','lfminquiry/review_v2.py','lfminquiry/format_recovery_v1.py','lfminquiry/common_v1.py']:
        sources.append(ROOT/p)
    inputs=[ROOT/'family-runtime-lock.json',OUT/'preflight.json']
    for parent,which in CHECKPOINTS.values():inputs.extend(ROOT/'campaigns'/parent/which/p for p in ['model.json','calibration.json'])
    m={'campaign':OUT.name,'plan_identity':identity(plan),'sources':{p.relative_to(ROOT).as_posix():digest(p) for p in sources},'inputs':{p.relative_to(ROOT).as_posix():digest(p) for p in inputs},'prior_catalogue_sha256':digest(ROOT/'site-source/catalogue.json')}
    assert not (OUT/'manifest.json').exists(),'Manifest already frozen'
    write(OUT/'manifest.json',m);return m
