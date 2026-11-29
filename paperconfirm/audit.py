"""Reconstruct journal identities, exact forced histories and accepted review provenance."""
import json,sqlite3
from paperconfirm.common import ROOT,OUT,read,write,verify,identity,digest,rows
from paperconfirm.plan import CHECKPOINTS
from paperconfirm.review import accept,validate_row,eligible_rows

def audit():
    manifest=verify();data=rows();by={r['id']:r for r in data};assert len(by)==len(data)==4000
    counts={};restored=0;ineligible=0
    for name in CHECKPOINTS:
        with sqlite3.connect((OUT/name/'jobs.sqlite').resolve().as_uri()+'?mode=ro',uri=True) as c:
            ident=c.execute("SELECT value FROM metadata WHERE key='identity'").fetchone()[0]
            assert ident==identity({'manifest':identity(manifest),'checkpoint':name})
            allrows=c.execute('SELECT id,config,result,status FROM jobs').fetchall();counts[name]=len(allrows)
            for key,cfg,result,status in allrows:
                cfg=json.loads(cfg);result=json.loads(result);assert status=='complete'
                assert key==identity({'identity':ident,'config':cfg})
                if cfg['type']=='history':
                    source=by[cfg['history_source_job_id']];assert source['checkpoint']==name
                    assert source['result']['token_ids']==cfg['history_token_ids']
                    if result['eligible']:
                        assert result['forced_prefix_token_ids']==cfg['history_token_ids'][:cfg['branch_tokens']]
                        assert result['release_intervention_off'] and all(t<cfg['branch_tokens'] for t in result['active_prediction_positions'])
                        if cfg.get('cache_restore')=='all' or cfg['condition']=='baseline':
                            assert result['token_ids']==result['batch_baseline']['token_ids'] and result['release_js']==0
                            restored+=cfg.get('cache_restore')=='all'
                    else:ineligible+=1
                if cfg['condition']=='baseline' and result.get('eligible',True):assert result['token_ids']==result['batch_baseline']['token_ids']
    expected={r['id']:r for r in eligible_rows(data)};reviews={}
    for who in ('Terra','Sol'):
        folder=OUT/'reviews'/who;stored=read(folder/'accepted.json');replayed={};seen_requested=set();attempts=0
        for request in sorted(folder.glob('*.request.json')):
            spec=read(request);attempts+=1
            assert all(s['id'] not in replayed for s in spec['source']),'Previously valid annotation requested again'
            assert all(s==expected[s['id']] for s in spec['source'])
            stem=request.name.removesuffix('.request.json')
            try:valid=accept(folder,stem)
            except Exception:continue
            assert not set(valid)&set(replayed);replayed.update(valid)
        assert attempts<=200 and stored==replayed
        for key,value in stored.items():validate_row(value['rating'],expected[key])
        reviews[who]={'assigned':len(expected),'accepted':len(stored),'missing':len(expected)-len(stored),'requests':attempts,'ceiling':200}
    # Historical records and model pins are never rewritten by this campaign.
    assert digest(ROOT/'site-source/catalogue.json')==manifest['prior_catalogue_sha256'] or (OUT/'catalogue-provenance.json').exists()
    result={'passed':True,'measurement_complete':True,'assessment_complete':all(x['missing']==0 for x in reviews.values()),
        'jobs':counts,'total_assignments':len(data),'ineligible':ineligible,'eligible':len(expected),'exact_full_cache_restorations':restored,
        'reviews':reviews,'manifest_identity':identity(manifest),'scope':'Read-only journal/source/text/reference replay and first-valid-row provenance. Semantic truth and human validation are separate.'}
    write(OUT/'audit.json',result);return result
