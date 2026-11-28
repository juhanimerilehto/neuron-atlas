"""Native cached generation plus explicitly crossed, fixed-history release experiments."""
import importlib.util
import torch
from lfminquiry.common_v1 import ROOT

spec=importlib.util.spec_from_file_location('lfminquiry_timing_base',ROOT/'lfmfollow/timed_actor_v1.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
old_mask=base.position_mask


def position_mask(timing,call,length,device):
    if timing.startswith('until_'):
        end=int(timing.split('_')[1]);assert 1<=end<=512
        positions=torch.arange(1-length,1,device=device) if call==0 else torch.full((length,),call,device=device)
        return positions<end
    return old_mask(timing,call,length,device)


base.position_mask=position_mask


def js(logits,other):
    if torch.equal(logits,other):return 0.
    p=logits.float().log_softmax(-1);q=other.float().log_softmax(-1)
    mix=torch.logaddexp(p,q)-torch.log(torch.tensor(2.,device=p.device))
    return float((.5*(p.exp()*(p-mix)).sum()+.5*(q.exp()*(q-mix)).sum()).clamp_min(0))


class Worker(base.Worker):
    @torch.inference_mode()
    def history(self,configs):
        assert len({(c['prompt'],c['branch_tokens'],c['max_tokens']) for c in configs})==1
        branch=configs[0]['branch_tokens'];assert branch>=1
        result=[None]*len(configs)
        good=[]
        for i,cfg in enumerate(configs):
            prefix=cfg['history_token_ids']
            if len(prefix)<branch or any(t in self.eos for t in prefix[:branch]):
                result[i]={'eligible':False,'reason':'Frozen source history ends before the assigned branch; no post-EOS forcing.',
                    'text':'','token_ids':[],'termination':'ineligible_history','batch_baseline':{'text':'','token_ids':[],'termination':'ineligible_history'}}
            else:good.append((i,cfg))
        if not good:return result
        selected=[c for _,c in good]
        anchors=[{**c,'condition':'baseline'} for c in selected]
        all_configs=selected+anchors;count=len(all_configs);n=len(selected)
        encoded=self.encode(selected[0]['prompt']);prompt_length=encoded.input_ids.shape[1]
        inputs={k:v.repeat(count,1) for k,v in encoded.items()}
        histories=torch.tensor([c['history_token_ids'][:branch] for c in all_configs],device=self.device)
        with self.hook(all_configs) as diagnostics:
            output=self.model(**inputs,use_cache=True,logits_to_keep=1)
            cache=output.past_key_values
            for step in range(1,branch+1):
                output=self.model(input_ids=histories[:,step-1:step],past_key_values=cache,
                    attention_mask=torch.ones(count,prompt_length+step,dtype=torch.long,device=self.device),use_cache=True,logits_to_keep=1)
                cache=output.past_key_values
            release=output.logits[:,-1].float().clone();assert torch.isfinite(release).all()
            logits=release;tokens=[[] for _ in all_configs];done=[False]*count
            for offset in range(selected[0]['max_tokens']):
                next_ids=logits.argmax(-1)
                for row,t in enumerate(next_ids.tolist()):
                    if not done[row]:tokens[row].append(t);done[row]=t in self.eos
                if all(done) or offset+1==selected[0]['max_tokens']:break
                output=self.model(input_ids=next_ids[:,None],past_key_values=cache,
                    attention_mask=torch.ones(count,prompt_length+branch+offset+1,dtype=torch.long,device=self.device),use_cache=True,logits_to_keep=1)
                cache=output.past_key_values;logits=output.logits[:,-1].float()
        values=[{'text':self.tok.decode(ids,skip_special_tokens=True),'token_ids':ids,
            'termination':'eos' if ids and ids[-1] in self.eos else 'max_tokens'} for ids in tokens]
        for row,(index,cfg) in enumerate(good):
            value=values[row];value.update(eligible=True,batch_baseline=values[row+n],batch_width=count,
                assistant_prefix_context=self.tok.decode(cfg['history_token_ids'][:branch],skip_special_tokens=True),
                forced_prefix_token_ids=cfg['history_token_ids'][:branch],first_free_prediction_index=branch,
                release_js_to_same_history_unmodified=js(release[row],release[row+n]),
                release_js_to_assigned_rows={c['setting']:js(release[row],release[j]) for j,c in enumerate(selected)})
            top=release[row].log_softmax(-1).topk(12)
            value['release_top_logprobs']=[{'token_id':int(i),'logprob':float(v)} for i,v in zip(top.indices,top.values)]
            positions=sorted({e['call'] for e in diagnostics['trace'] if e['call']<branch+len(value['token_ids']) and bool(e['active'][row])})
            assert all(p<branch for p in positions),'The intervention must end before release logits are computed'
            if cfg['condition']=='baseline':assert value['token_ids']==value['batch_baseline']['token_ids']
            value['intervention']={'sites':cfg['sites'],'timing':cfg['timing'],'active_prediction_positions':positions,
                'release_intervention_off':True,'paired_baseline_policy':'Unmodified execution of the exact same forced assistant history in the same physical batch.',
                'clock':'Prediction0 is the last prompt position. At branch k, k assistant tokens have been forced; prediction k is the first released token.'}
            result[index]=value
        return result
