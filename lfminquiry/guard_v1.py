"""Per-stage process ownership across parent restarts; numerical modules stay frozen."""
import msvcrt,runpy,sys
from lfminquiry.common_v1 import PROGRAM

target=sys.argv[1];stages={'map_v1':'02-language-topic-map','persistence_v1':'03-state-and-token-history'}
assert target in stages
with (PROGRAM/'stages'/stages[target]/'.worker.lock').open('a+b') as lock:
    lock.seek(0)
    if not lock.read(1):lock.write(b'0');lock.flush()
    lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    try:
        sys.argv=[target];runpy.run_module('lfminquiry.'+target,run_name='__main__')
    finally:
        lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
