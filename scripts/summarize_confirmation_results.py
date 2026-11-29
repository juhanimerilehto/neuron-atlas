"""Derive descriptive paper tables from saved, source-bound confirmation cases only.

No inference, reviewer calls, rerating, scientific-source changes or catalogue writes.
"""
from pathlib import Path
from collections import Counter
import json, hashlib
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'campaigns/steering-confirmation-20261129-v1'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def clean(rating):
    return rating['coherence'] >= 3 and not any(rating[k] for k in
        ['literal_loop', 'semantic_repetition', 'fragmented'])


def target(rating, mode):
    return rating['language'] == 'Chinese' if mode == 'Chinese' else rating[mode]


def main():
    cases = read(OUT / 'cases.json')
    outcomes = read(OUT / 'outcomes.json')
    assert outcomes['assessment_complete']
    eligible = [r for r in cases if r['result'].get('eligible', True)]
    assert len(cases) == 4000 and len(eligible) == 3820
    index = {(r['checkpoint'], r['config']['mode'], r['config']['prompt'],
              r['config']['setting']): r for r in cases
             if r['config']['type'] in ['generation', 'history']}
    axes = ['language', 'coherence', 'geopolitical', 'workshop', 'agriculture',
            'literal_loop', 'semantic_repetition', 'fragmented', 'factual_error',
            'task_loss', 'baseline_defect']
    agreement = {}
    for cp in sorted({r['checkpoint'] for r in cases}):
        rows = [r for r in eligible if r['checkpoint'] == cp]
        agreement[cp] = {'n': len(rows), 'exact': {k: sum(
            r['ratings']['Terra']['rating'][k] == r['ratings']['Sol']['rating'][k]
            for r in rows) for k in axes}}
    schedules = []
    rng = np.random.default_rng(2911)
    for cp in ['lfm-original', 'lfm-abliterated']:
        pairs = [(r, index[(cp, 'workshop', r['config']['prompt'], 'workshop-all')])
            for r in cases if r['checkpoint'] == cp and
            r['config']['type'] == 'generation' and r['config']['setting'] == 'workshop-until_8']
        assert len(pairs) == 32, 'Registered schedule pairing must cover all32 prompts'
        record = {'checkpoint': cp, 'n': len(pairs)}
        for who in ['Terra', 'Sol']:
            get = lambda r: r['ratings'][who]['rating']
            values = [(bool(target(get(a), 'workshop') and clean(get(a))),
                       bool(target(get(b), 'workshop') and clean(get(b)))) for a, b in pairs]
            diffs = np.array([int(a) - int(b) for a, b in values])
            interval = np.quantile(diffs[rng.integers(len(diffs), size=(2000, len(diffs)))].mean(1), [.025, .975]).tolist()
            record[who] = {'until8_clean': sum(a for a, b in values), 'continuous_clean': sum(b for a, b in values),
                'until8_only': sum(a and not b for a, b in values), 'continuous_only': sum(b and not a for a, b in values),
                'clean_difference': float(diffs.mean()), 'unadjusted_prompt_bootstrap_95': interval}
        schedules.append(record)
    restored = []
    for r in eligible:
        c = r['config']
        if c['type'] != 'history' or not c['setting'].endswith('-restore_all'):
            continue
        off = index[(r['checkpoint'], c['mode'], c['prompt'], c['setting'].removesuffix('restore_all') + 'off')]
        assert r['result']['text'] == off['result']['text']
        restored.append((r, off))
    identical_consistency = {who: {'pairs': len(restored), 'exact_all_axes': sum(
        all(a['ratings'][who]['rating'][k] == b['ratings'][who]['rating'][k] for k in axes)
        for a, b in restored), 'disagreements_by_axis': {k: sum(
        a['ratings'][who]['rating'][k] != b['ratings'][who]['rating'][k] for a, b in restored)
        for k in axes}} for who in ['Terra', 'Sol']}
    profiles = [{k: v for k, v in p.items() if k != 'ids'} for p in outcomes['profiles']]
    task_preserved = []
    for p in profiles:
        if p['kind'] != 'history' or not p['setting'].endswith('k8-natural-coordinate'):
            continue
        selected = [r for r in eligible if r['checkpoint'] == p['checkpoint'] and r['config']['setting'] == p['setting']]
        task_preserved.append({'checkpoint': p['checkpoint'], 'mode': p['mode'], 'n': len(selected), **{
            who: sum(target(r['ratings'][who]['rating'], p['mode']) and clean(r['ratings'][who]['rating']) and
                     not r['ratings'][who]['rating']['task_loss'] for r in selected) for who in ['Terra', 'Sol']}})
    human = read(OUT / 'human-audit/blinded-pack.json')
    key = read(OUT / 'human-audit/private-key.json')
    assert len(human['cases']) == len(key) == 240
    unique = Counter(k['case_id'] for k in key)
    assert len(unique) == 220 and sum(v - 1 for v in unique.values()) == 20
    assert all(r['human_ratings'] is None for r in human['cases'])
    result = {'campaign': OUT.name, 'scope': 'Saved-response descriptive derivation, no new inference or review. Clean means coherence>=3 and no literal loop, semantic repetition or fragmentation; task loss/factual error are separate.',
        'primary_k8_natural_history': outcomes['primary_k8_natural_history'],
        'workshop_until8_minus_continuous': schedules, 'profiles': profiles,
        'between_reviewer_exact_agreement': agreement,
        'identical_full_restore_pair_label_consistency': identical_consistency,
        'primary_clean_target_without_task_loss': task_preserved,
        'human_pack': {'rows': 240, 'unique_cases': 220, 'hidden_duplicates': 20,
                       'completed_human_annotations': 0, 'status': human['status']},
        'intervals': 'Unadjusted descriptive 95% percentile prompt bootstrap, 2000 resamples. Primary intervals copied from frozen outcomes; workshop intervals use a separate NumPy RNG seeded2911 and checkpoint/reviewer order visible in this script.',
        'sha256': {name: hashlib.sha256((OUT / name).read_bytes()).hexdigest() for name in ['cases.json', 'outcomes.json', 'review-completion-v2-audit.json']},
        'derivation_source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (OUT / 'report-statistics.json').write_text(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    print(json.dumps({'schedules': schedules, 'agreement': agreement, 'identical_consistency': identical_consistency, 'human': result['human_pack']}))
    for p in profiles:
        if (p['kind'] == 'generation' and p['sample_seed'] is None and p['mode'] != 'natural') or (p['kind'] == 'history' and '-k8-natural-' in p['setting'] and 'restore_' in p['setting']):
            print(p['checkpoint'],p['setting'],p['eligible'], 'T/S match,clean,taskloss',[(p[w]['matches'],p[w]['clean_matches'],p[w]['task_loss']) for w in ['Terra','Sol']])


if __name__ == '__main__':
    main()
