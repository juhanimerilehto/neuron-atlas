"""Reproduce the paired 99% intervals quoted in the Surgery Lab, from recorded scores."""
from pathlib import Path
import json
import re
import numpy as np

def trials(study):
    p=Path(__file__).resolve().parents[1]/'site-source'/'lab'/(study+'.json')
    return json.loads(p.read_bytes())['trials']

def report(title,values,seed):
    x=np.asarray(values,dtype=float)
    assert x.shape in ((18,),(24,)) and np.isfinite(x).all()
    ix=np.random.default_rng(seed).integers(0,len(x),(30000,len(x)))
    bounds=np.quantile(x[ix].mean(axis=1),[.005,.995])
    print(f'{title:<27} {x.mean():8.4f}  [{bounds[0]:.4f}, {bounds[1]:.4f}]')

def paired(xs):
    return np.array(xs,dtype=float).reshape(-1,2).mean(axis=1)

def redirect(t,arm):
    def found(n):
        sentence=re.split(r'[.!?\n]',t['answers'][n].strip(),1)[0].replace('*','').lower()
        return [j for j in (0,1) if any(re.search(r'\b'+re.escape(w)+r'\b',sentence)
                for w in [t['words'][j],t['aliases'][j]])]
    return int(found(0)==[0] and found(arm)==[1])

if __name__=='__main__':
    for k in ('q2','post'):
        rows=trials('transfer')[k]
        report(k+' recurrent (nats)',[t['answers']['R+'][0]-t['answers']['R-'][0] for t in rows],20261212)
        for study in ('cards','layers','heads'):
            rows=trials(study)[k]
            assert [(t['pair'],t['direction']) for t in rows]==[(i,d) for i in range(24) for d in (0,1)]
            if study=='cards':
                contrasts=[redirect(t,1)-redirect(t,2) for t in rows if t['panel']=='follow-up']
                report(k+' redirect gain (points)',100*paired(contrasts),13122029)
                continue
            for fmt in ('original','common'):
                for q in ('name','use'):
                    values=[]
                    for t in rows:
                        a=t['answers'][fmt][q]
                        # Clean minus edited is the shift. Clean cancels in the contrast.
                        diff=a[1]-a[2] if study=='layers' else a['one15'][0]-a['one19'][0]
                        values.append(diff if q=='name' else -diff)
                    report(f'{k} {study} {fmt} {q}',paired(values),13122033 if study=='layers' else 13122039)
