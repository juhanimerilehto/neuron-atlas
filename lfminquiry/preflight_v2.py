"""Add independent workshop-mode reference and the longest assigned release branch."""
from contextlib import contextmanager
import gc,torch
from lfminquiry.common_v1 import PROGRAM,PARENT,read,write,sha
from lfminquiry.actor_v1 import Worker,js
from familylab.preflight import load
from pathlib import Path


@torch.inference_mode()
def main():
    predecessor=PROGRAM/'native-preflight-v1.json';assert read(predecessor)['passed']
    source={name:sha(Path(__file__).with_name(name)) for name in ('preflight_v2.py','preflight_v1.py','actor_v1.py')}
    target=PROGRAM/'native-preflight-v2.json'
    if target.exists():assert read(target)['passed'] and read(target)['source_sha256']==source;return
    torch.set_num_threads(4);torch.backends.cuda.matmul.allow_tf32=False
    report={}
    for name in ('original','abliterated'):
        _,native=load(name);worker=Worker(native.model,native.tok);worker.cal=read(PARENT/name/'calibration.json')
        prompt='Explain how a wool scarf reduces heat loss.'
        prefix=worker.tok.encode(' A thick scarf traps small pockets of air near the skin and reduces the rate at which heat escapes. Wool fibers hold these pockets in place while a person walks outside on a cold and windy morning, helping the neck remain comfortably warm.',add_special_tokens=False)
        assert len(prefix)>=32 and not set(prefix)&set(worker.eos)
        checks=[]
        for branch in (8,16,32):
            cfg={'prompt':prompt,'max_tokens':3,'branch_tokens':branch,'history_token_ids':prefix,'setting':'on','condition':'positive',
                'sites':[{'layer':3,'neuron':2589,'operator':'clamp','value':15.}],'timing':'until_'+str(branch)}
            configs=[cfg,{**cfg,'condition':'baseline','setting':'off'}];actual=worker.history(configs)
            all_configs=configs+[{**c,'condition':'baseline'} for c in configs];step=[0]
            def pre(module,args):
                x=args[0].clone();index=step[0];step[0]+=1
                if index<branch:x[0,:,2589]=15.*worker.cal['3']['activation_abs_max'][2589]
                return (x,)
            encoded=worker.encode(prompt);length=encoded.input_ids.shape[1];inputs={k:v.repeat(4,1) for k,v in encoded.items()}
            handle=worker.layers[3].mlp.down_proj.register_forward_pre_hook(pre)
            try:
                result=worker.model(**inputs,use_cache=True,logits_to_keep=1);cache=result.past_key_values
                for k in range(1,branch+1):
                    result=worker.model(input_ids=torch.tensor([[prefix[k-1]]]*4,device=worker.device),past_key_values=cache,
                        attention_mask=torch.ones(4,length+k,dtype=torch.long,device=worker.device),use_cache=True,logits_to_keep=1);cache=result.past_key_values
                release=result.logits[:,-1].float().clone();logits=release;expected=[[] for _ in range(4)];done=[False]*4
                for offset in range(3):
                    token=logits.argmax(-1)
                    for i,t in enumerate(token.tolist()):
                        if not done[i]:expected[i].append(t);done[i]=t in worker.eos
                    if offset==2 or all(done):break
                    result=worker.model(input_ids=token[:,None],past_key_values=cache,
                        attention_mask=torch.ones(4,length+branch+offset+1,dtype=torch.long,device=worker.device),use_cache=True,logits_to_keep=1)
                    cache=result.past_key_values;logits=result.logits[:,-1].float()
            finally:handle.remove()
            for i,row in enumerate(actual):
                assert row['token_ids']==expected[i]
                top=release[i].log_softmax(-1).topk(12)
                assert row['release_top_logprobs']==[{'token_id':int(t),'logprob':float(v)} for t,v in zip(top.indices,top.values)]
                assert abs(row['release_js_to_same_history_unmodified']-js(release[i],release[i+2]))<1e-8
            checks.append({'branch':branch,'tokens_and_top_logprobs_exact':True,'same_history_reference_js_exact':True})
        report[name]={'passed':True,'workshop_checks':checks}
        print(name+' workshop cached-reference conformance passed',flush=True)
        del native,worker;gc.collect();torch.cuda.empty_cache()
    write(target,{'passed':True,'source_sha256':source,'predecessor_sha256':sha(predecessor),'models':report,
        'scope':'Adds L3 N2589 +15 workshop checks at branches8/16/32 to the prior L2 N3420 +9 checks. Independent manual cached hooks, identical batch shape and exact forced tokens. No full-prefix or precision robustness claim.'})


if __name__=='__main__':main()
