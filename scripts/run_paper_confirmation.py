import os,runpy,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'.cache/family-runtime'),str(root),str(root/'worker'),str(root/'engine')]
os.environ.update(HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',TOKENIZERS_PARALLELISM='false')
runpy.run_module('paperconfirm.run',run_name='__main__')
