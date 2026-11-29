"""Native cached confirmation with explicit row-wise stored-state restoration."""
from contextlib import contextmanager
from types import SimpleNamespace
import torch
from extreme.worker import Worker as Base
from lfminquiry.actor_v1 import position_mask,js

class Worker(Base):
    def __init__(self,model,tokenizer,calibration):
        super().__init__(model,tokenizer,calibration)
        if model.config.model_type=='lfm2':
            self.layers=[SimpleNamespace(mlp=SimpleNamespace(down_proj=x.feed_forward.w2)) for x in model.model.layers]
        assert model.config.model_type in ('lfm2','qwen3')

    @contextmanager
    def hook(self, configs):
        handles, groups, trace, calls = [], {}, [], {}
        for row, cfg in enumerate(configs):
            if cfg['condition'] == 'baseline':
                continue
            sites = cfg.get('sites') or [{'layer': cfg['layer'], 'neuron': cfg['neuron'], 'operator': 'clamp',
                'value': cfg.get('factor', 1.) * (1 if cfg['condition'] == 'positive' else -1) if cfg['condition'] != 'off' else 0.}]
            assert len({(s['layer'], s['neuron']) for s in sites}) == len(sites)
            for site in sites:
                assert 0 <= site['layer'] < len(self.layers) and 0 <= site['neuron'] < self.layers[site['layer']].mlp.down_proj.in_features
                groups.setdefault(site['layer'], {}).setdefault(row, []).append(site)
        def attach(layer, rows):
            projection = self.layers[layer].mlp.down_proj
            calls[layer] = 0
            captured = {}
            directions = {}
            for row in rows:
                if configs[row].get('random_index') is not None:
                    generator = torch.Generator().manual_seed(880100 + layer * 1000 + configs[row]['random_index'])
                    vector = torch.randn(projection.out_features, generator=generator).to(self.device)
                    directions[row] = vector / vector.norm()
            def pre(module, args):
                original = args[0]; changed = original.clone(); call = calls[layer]; calls[layer] += 1
                pushes = {}; norms = torch.zeros(len(configs), device=self.device)
                active = torch.zeros(len(configs), dtype=torch.bool, device=self.device)
                for row, sites in rows.items():
                    mask = position_mask(configs[row].get('timing', 'all'), call, original.shape[1], self.device)
                    indices = torch.tensor([s['neuron'] for s in sites], device=self.device)
                    natural = original[row].index_select(1, indices)
                    targets = []
                    for column, site in enumerate(sites):
                        source = natural[:, column].float(); value = site['value']
                        if site['operator'] == 'scale':
                            target = source * value
                        else:
                            target_value = value * self.cal[str(layer)]['activation_abs_max'][site['neuron']]
                            target = torch.full_like(source, target_value) if site['operator'] == 'clamp' else source + target_value
                        targets.append(torch.where(mask, target.to(original.dtype), natural[:, column]))
                    desired = torch.stack(targets, dim=1)
                    delta = desired.float() - natural.float()
                    write = delta @ projection.weight[:, indices].detach().float().T
                    requested_norm = write.norm(dim=-1)
                    norms[row] = requested_norm.max()
                    active[row] = (delta != 0).any()
                    if row in directions:
                        pushes[row] = (requested_norm[:, None] * directions[row][None, :]).to(original.dtype)
                    else:
                        for column, site in enumerate(sites):
                            changed[row, :, site['neuron']] = desired[:, column]
                captured['pushes'] = pushes
                trace.append({'layer': layer, 'call': call, 'norms': norms, 'active': active})
                return (changed,)
            def post(module, args, output):
                if not captured.get('pushes'):
                    return output
                result = output.clone()
                for row, push in captured['pushes'].items():
                    result[row] += push
                return result
            handles.extend([projection.register_forward_pre_hook(pre), projection.register_forward_hook(post)])
        try:
            for layer, rows in groups.items():
                attach(layer, rows)
            yield {'trace': trace, 'calls': calls}
        finally:
            for handle in handles:
                handle.remove()

    def decode_values(self,ids):
        return [{'text':self.tok.decode(x,skip_special_tokens=True),'token_ids':x,
                 'termination':'eos' if x and x[-1] in self.eos else 'max_tokens'} for x in ids]

    def choose(self,logits,configs,generators):
        if not configs[0].get('sample_seed'):return logits.argmax(-1)
        p=(logits.float()/0.7).softmax(-1);sorted_p,indices=p.sort(descending=True)
        remove=sorted_p.cumsum(-1)-sorted_p>0.9;sorted_p[remove]=0
        return torch.stack([indices[i,torch.multinomial(sorted_p[i],1,generator=g)[0]] for i,g in enumerate(generators)])

    @torch.inference_mode()
    def generate(self,configs):
        assert len({(c['prompt'],c['max_tokens'],c.get('sample_seed')) for c in configs})==1
        anchor={**configs[0],'condition':'baseline'};anchor.pop('random_index',None)
        cs=configs+[anchor];encoded=self.encode(cs[0]['prompt']);length=encoded.input_ids.shape[1]
        inputs={k:v.repeat(len(cs),1) for k,v in encoded.items()}
        tokens=[[] for c in cs];done=[False]*len(cs)
        generators=[torch.Generator(device=self.device).manual_seed(c.get('sample_seed',0)) for c in cs]
        with self.hook(cs) as diagnostics:
            output=self.model(**inputs,use_cache=True,logits_to_keep=1);cache=output.past_key_values
            for step in range(cs[0]['max_tokens']):
                nxt=self.choose(output.logits[:,-1].float(),cs,generators)
                for i,t in enumerate(nxt.tolist()):
                    if not done[i]:tokens[i].append(t);done[i]=t in self.eos
                if all(done) or step+1==cs[0]['max_tokens']:break
                output=self.model(input_ids=nxt[:,None],past_key_values=cache,
                    attention_mask=torch.ones(len(cs),length+step+1,dtype=torch.long,device=self.device),use_cache=True,logits_to_keep=1)
                cache=output.past_key_values
        values=self.decode_values(tokens)
        for i,v in enumerate(values[:-1]):
            active=sorted({t['call'] for t in diagnostics['trace'] if t['call']<len(v['token_ids']) and bool(t['active'][i])})
            v.update(eligible=True,batch_baseline=values[-1],batch_width=len(cs),intervention={'active_prediction_positions':active,'timing':cs[i]['timing'],'sites':cs[i]['sites']})
            if cs[i]['condition']=='baseline':assert v['token_ids']==values[-1]['token_ids']
        return values[:-1]

    def restore(self,cache,configs,n):
        recorded={}
        for i,c in enumerate(configs):
            mode=c.get('cache_restore')
            if not mode:continue
            names=[]
            for li,layer in enumerate(cache.layers):
                if mode in ('all','attention'):
                    for attr in ('keys','values'):
                        t=getattr(layer,attr,None)
                        if isinstance(t,torch.Tensor) and t.numel():t[i].copy_(t[i+n]);names.append(f'{li}.{attr}')
                if mode in ('all','convolution'):
                    for attr in ('conv_states','recurrent_states'):
                        states=getattr(layer,attr,{})
                        for key,t in states.items():
                            if isinstance(t,torch.Tensor) and t.numel():t[i].copy_(t[i+n]);names.append(f'{li}.{attr}.{key}')
            assert names,'Requested cache component was not found'
            recorded[i]=names
        return recorded

    @torch.inference_mode()
    def history(self,configs):
        assert len({(c['prompt'],c['branch_tokens'],c['max_tokens']) for c in configs})==1
        k=configs[0]['branch_tokens'];result=[None]*len(configs);good=[]
        for i,c in enumerate(configs):
            if len(c['history_token_ids'])<k or any(t in self.eos for t in c['history_token_ids'][:k]):
                result[i]={'eligible':False,'reason':'Saved source ended before branch; no post-EOS forcing','text':'','token_ids':[],'termination':'ineligible_history'}
            else:good.append((i,c))
        if not good:return result
        selected=[c for _,c in good];n=len(selected)
        anchors=[{**c,'condition':'baseline','cache_restore':None} for c in selected];cs=selected+anchors
        encoded=self.encode(cs[0]['prompt']);length=encoded.input_ids.shape[1]
        inputs={key:v.repeat(len(cs),1) for key,v in encoded.items()}
        histories=torch.tensor([c['history_token_ids'][:k] for c in cs],device=self.device)
        restored={}
        with self.hook(cs) as diagnostics:
            output=self.model(**inputs,use_cache=True,logits_to_keep=1);cache=output.past_key_values
            for step in range(1,k+1):
                if step==k:restored=self.restore(cache,selected,n)
                output=self.model(input_ids=histories[:,step-1:step],past_key_values=cache,
                    attention_mask=torch.ones(len(cs),length+step,dtype=torch.long,device=self.device),use_cache=True,logits_to_keep=1)
                cache=output.past_key_values
            release=output.logits[:,-1].float().clone();assert torch.isfinite(release).all()
            tokens=[[] for c in cs];done=[False]*len(cs)
            for offset in range(cs[0]['max_tokens']):
                nxt=output.logits[:,-1].argmax(-1)
                for i,t in enumerate(nxt.tolist()):
                    if not done[i]:tokens[i].append(t);done[i]=t in self.eos
                if all(done) or offset+1==cs[0]['max_tokens']:break
                output=self.model(input_ids=nxt[:,None],past_key_values=cache,
                    attention_mask=torch.ones(len(cs),length+k+offset+1,dtype=torch.long,device=self.device),use_cache=True,logits_to_keep=1)
                cache=output.past_key_values
        values=self.decode_values(tokens)
        for i,(destination,c) in enumerate(good):
            v=values[i];active=sorted({t['call'] for t in diagnostics['trace'] if t['call']<k+len(v['token_ids']) and bool(t['active'][i])})
            assert all(x<k for x in active),'Intervention active at or after release'
            if c['condition']=='baseline' or c.get('cache_restore')=='all':
                assert torch.equal(release[i],release[i+n]) and v['token_ids']==values[i+n]['token_ids'],'Untouched/full-restored anchor mismatch'
            v.update(eligible=True,batch_baseline=values[i+n],batch_width=len(cs),forced_prefix_token_ids=c['history_token_ids'][:k],
                assistant_prefix_context=self.tok.decode(c['history_token_ids'][:k],skip_special_tokens=True),
                joined_text=self.tok.decode(c['history_token_ids'][:k]+v['token_ids'],skip_special_tokens=True),
                release_js=js(release[i],release[i+n]),release_intervention_off=True,restored_components=restored.get(i,[]),
                active_prediction_positions=active,release_top_logprobs=[{'token_id':int(t),'logprob':float(s)} for s,t in zip(*release[i].log_softmax(-1).topk(12))])
            result[destination]=v
        return result

