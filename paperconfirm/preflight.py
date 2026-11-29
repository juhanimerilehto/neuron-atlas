import gc,time,torch
from paperconfirm.common import OUT,write,event
from paperconfirm.plan import CHECKPOINTS,modes,config
from paperconfirm.runtime import load

def main():
    torch.set_num_threads(4);torch.backends.cuda.matmul.allow_tf32=False;report={};executions=0
    for name in CHECKPOINTS:
        w=load(name);mode,l,n,d=modes(name)[0];prompt='Explain how a zipper joins the edges of a jacket.'
        base=config(prompt,mode,l,n,d,'natural',condition='baseline',cap=40)
        # Check every mixed-row batch against an untouched physical anchor.
        configs=[base,config(prompt,mode,l,n,d,'on','until_8',cap=40),config(prompt,mode,l,n,d,'random','until_8',cap=40,random_index=0)]
        start=time.monotonic();v=w.generate(configs);executions+=len(configs)
        assert len(v[0]['token_ids'])>=8,'Technical history too short'
        hist=[]
        for condition in ['off','coordinate','random0','restore_all']+(['restore_attention','restore_convolution'] if name.startswith('lfm') else []):
            c=config(prompt,mode,l,n,d,condition,'until_8',cap=12,type='history',branch_tokens=8,history_token_ids=v[0]['token_ids'])
            if condition=='off':c['condition']='baseline'
            if condition=='random0':c['random_index']=0
            if condition.startswith('restore_'):c['cache_restore']=condition[8:]
            hist.append(c)
        h=w.history(hist);executions+=len(hist)
        # Explicit manual clamp on a second, non-study prompt must match the production hook logits.
        e=w.encode('Explain the purpose of a cupboard hinge.');module=w.layers[l].mlp.down_proj
        target=d*w.cal[str(l)]['activation_abs_max'][n]
        def manual(m,args):
            x=args[0].clone();x[...,n]=target;return (x,)
        handle=module.register_forward_pre_hook(manual)
        with torch.inference_mode():ref=w.model(**e,use_cache=False,logits_to_keep=1).logits.clone()
        handle.remove()
        c=config('',mode,l,n,d,'all')
        with torch.inference_mode(),w.hook([c]):actual=w.model(**e,use_cache=False,logits_to_keep=1).logits
        executions+=2;assert torch.equal(ref,actual)
        sample={**base,'sample_seed':101,'max_tokens':12};a=w.generate([sample]);b=w.generate([sample]);executions+=2
        assert a[0]['token_ids']==b[0]['token_ids']
        assert all(not layer.mlp.down_proj._forward_hooks and not layer.mlp.down_proj._forward_pre_hooks for layer in w.layers)
        report[name]={'passed':True,'manual_clamp_exact':True,'full_cache_restore_exact':True,'baseline_exact':True,
            'seeded_repeat_exact':True,'history_conditions':[c['setting'] for c in hist],
            'restored_components':{c['setting']:r['restored_components'] for c,r in zip(hist,h)},'seconds':time.monotonic()-start}
        del w;gc.collect();torch.cuda.empty_cache();event('preflight',checkpoint=name,executions=executions)
    assert executions<=128
    write(OUT/'preflight.json',{'passed':True,'executions':executions,'limit':128,'checkpoints':report,'scope':'Dedicated technical prompts only; no study-prompt measurement or selection.'})
