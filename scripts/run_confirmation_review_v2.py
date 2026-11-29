import os,runpy,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'.cache/family-runtime'),str(root),str(root/'worker'),str(root/'engine')]
os.environ.update(HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',TOKENIZERS_PARALLELISM='false')
if sys.argv[1]=='prepare':
    from confirmreview.prepare import main
else:
    from confirmreview.worker import main
try:main()
except Exception as exc:
    from confirmreview.common import event
    event('review_recovery_needs_attention',error_type=type(exc).__name__,error=str(exc));raise
