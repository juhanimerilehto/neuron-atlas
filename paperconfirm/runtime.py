import gc,torch
from pathlib import Path
from transformers import AutoConfig,AutoModelForCausalLM,AutoTokenizer,GenerationConfig
from paperconfirm.common import ROOT,read,digest
from paperconfirm.plan import CHECKPOINTS
from paperconfirm.actor import Worker

def load(name):
    from familylab.runtime import verify
    verify()
    parent,which=CHECKPOINTS[name];directory=ROOT/'campaigns'/parent
    info=read(directory/which/'model.json');original=read(directory/'original/model.json')
    # Verify checkpoint bytes against the retained pin before inference.
    snapshot=Path(info['snapshot'])
    for f,entry in info['files'].items():
        p=snapshot/f
        if f.endswith('.safetensors') and info.get('weight_path'):p=Path(info['weight_path'])
        assert digest(p)==entry['sha256'],'Pinned model file mismatch: '+str(p)
    config=AutoConfig.from_pretrained(original['snapshot'],local_files_only=True,trust_remote_code=False)
    generation=GenerationConfig.from_pretrained(original['snapshot'],local_files_only=True)
    weights=str(Path(info['weight_path']).parent) if info.get('weight_path') else info['snapshot']
    model=AutoModelForCausalLM.from_pretrained(weights,config=config,generation_config=generation,
        local_files_only=True,trust_remote_code=False,use_safetensors=True,dtype=torch.bfloat16,attn_implementation='sdpa').to('cuda').eval()
    tok=AutoTokenizer.from_pretrained(original['snapshot'],local_files_only=True,trust_remote_code=False)
    return Worker(model,tok,read(directory/'original/calibration.json'))

def release(w):
    del w;gc.collect();torch.cuda.empty_cache()
