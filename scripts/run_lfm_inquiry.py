"""Enter the existing pinned native runtime; never change historical entry points."""
import os,re,runpy,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'.cache/family-runtime'),str(root),str(root/'worker'),str(root/'engine')]
os.environ.update(NEURON_FAMILY='lfm',HF_HUB_DISABLE_TELEMETRY='1',TOKENIZERS_PARALLELISM='false')
module=sys.argv[1];assert re.fullmatch('[a-z][a-z0-9_]*_v[1-9][0-9]*',module)
sys.argv=[module,*sys.argv[2:]]
runpy.run_module('lfminquiry.'+module,run_name='__main__')
