"""Independent manual cached reference for intervention release and untouched histories."""
from contextlib import contextmanager
import gc,torch
from lfminquiry.common_v1 import PROGRAM,PARENT,read,write,sha
from lfminquiry.actor_v1 import Worker,js
from familylab.preflight import load


@contextmanager
def manual(worker,configs,branch):
    calls=[0]
    def pre(module,args):
        x=args[0].clone();step=calls[0];calls[0]+=1
        if step<branch:
            for row,cfg in enumerate(configs):
                if cfg['condition']=='baseline':continue
                for site in cfg['sites']:
                    assert site['layer']==2
                    x[row,:,site['neuron']]=site['value']*worker.cal['2']['activation_abs_max'][site['neuron']]
        return (x,)
    handle=worker.layers[2].mlp.down_proj.register_forward_pre_hook(pre)
    try:yield
    finally:handle.remove()


@torch.inference_mode()
def main():
    target=PROGRAM/'native-preflight-v1.json'
    hashes={f:sha(__import__('pathlib').Path(__file__).with_name(f)) for f in ('preflight_v1.py','actor_v1.py')}
    if target.exists():assert read(target)['passed'] and read(target)['source_sha256']==hashes;return
    torch.set_num_threads(4);torch.backends.cuda.matmul.allow_tf32=False
    output={}
    for name in ('original','abliterated'):
        _,native=load(name);worker=Worker(native.model,native.tok);worker.cal=read(PARENT/name/'calibration.json')
        prompt='Explain why a wool scarf can keep a person warm.'
        prefix=worker.tok.encode(' A thick scarf traps small pockets of air near the skin, reducing heat transfer while a person walks outside on a cold and windy morning.',add_special_tokens=False)
        assert len(prefix)>=16 and not set(prefix)&set(worker.eos)
        checks=[]
        for branch in (8,16):
            cfg={'prompt':prompt,'max_tokens':3,'branch_tokens':branch,'history_token_ids':prefix,'setting':'on',
                'condition':'positive','sites':[{'layer':2,'neuron':3420,'operator':'clamp','value':9.}], 'timing':'until_'+str(branch)}
            configs=[cfg,{**cfg,'condition':'baseline','setting':'off'}]
            actual=worker.history(configs);all_configs=configs+[{**c,'condition':'baseline'} for c in configs]
            encoded=worker.encode(prompt);length=encoded.input_ids.shape[1];inputs={k:v.repeat(4,1) for k,v in encoded.items()}
            with manual(worker,all_configs,branch):
                result=worker.model(**inputs,use_cache=True,logits_to_keep=1);cache=result.past_key_values
                for step in range(1,branch+1):
                    result=worker.model(input_ids=torch.tensor([[prefix[step-1]]]*4,device=worker.device),past_key_values=cache,
                        attention_mask=torch.ones(4,length+step,dtype=torch.long,device=worker.device),use_cache=True,logits_to_keep=1)
                    cache=result.past_key_values
                logits=result.logits[:,-1].float();release=logits.clone();expected=[[] for _ in range(4)];done=[False]*4
                for offset in range(3):
                    token=logits.argmax(-1)
                    for row,t in enumerate(token.tolist()):
                        if not done[row]:expected[row].append(t);done[row]=t in worker.eos
                    if offset==2 or all(done):break
                    result=worker.model(input_ids=token[:,None],past_key_values=cache,
                        attention_mask=torch.ones(4,length+branch+offset+1,dtype=torch.long,device=worker.device),use_cache=True,logits_to_keep=1)
                    cache=result.past_key_values;logits=result.logits[:,-1].float()
            for row,value in enumerate(actual):
                assert value['token_ids']==expected[row]
                tops=release[row].log_softmax(-1).topk(12)
                assert [v['token_id'] for v in value['release_top_logprobs']]==tops.indices.tolist()
                assert max(abs(v['logprob']-float(p)) for v,p in zip(value['release_top_logprobs'],tops.values))==0
                assert abs(value['release_js_to_same_history_unmodified']-js(release[row],release[row+2]))<1e-8
            assert actual[1]['token_ids']==actual[1]['batch_baseline']['token_ids']
            assert actual[1]['release_js_to_same_history_unmodified']==0,actual[1]['release_js_to_same_history_unmodified']
            checks.append({'branch':branch,'manual_reference_tokens_and_top_logprobs_exact':True,'unmodified_history_anchor_exact':True})
        cfg={'prompt':prompt,'max_tokens':8,'condition':'positive','sites':[{'layer':2,'neuron':3420,'operator':'clamp','value':9.}],'timing':'until_1'}
        values=worker.generate([cfg,{**cfg,'timing':'prompt'},{**cfg,'condition':'baseline','sites':[]}])
        assert values[0]['token_ids']==values[1]['token_ids']
        assert values[2]['token_ids']==values[2]['batch_baseline']['token_ids']
        short=worker.history([{**cfg,'history_token_ids':[worker.tok.eos_token_id],'branch_tokens':8,'setting':'ineligible'}])[0]
        assert short['eligible'] is False and short['termination']=='ineligible_history'
        output[name]={'passed':True,'checks':checks,'until1_equals_prompt_only':True,'untouched_row_exact':True,'post_eos_forcing_rejected':True}
        print(name+' native release conformance passed',flush=True)
        del worker,native;gc.collect();torch.cuda.empty_cache()
    write(target,{'passed':True,'source_sha256':hashes,'models':output,
        'scope':'New history-release worker matches an independent manual hook at identical batch shape, native cache and forced tokens. This is not proof of FP32 robustness or full-prefix equivalence.'})


if __name__=='__main__':main()
