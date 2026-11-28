"""Own the same stage lock while executing an explicitly versioned assessment recovery."""
import msvcrt,runpy,sys
from lfminquiry.common_v1 import PROGRAM

target=sys.argv[1]
stages={'map_recovery_v1':'02-language-topic-map','persistence_recovery_v1':'03-state-and-token-history'}
assert target in stages
with (PROGRAM/'stages'/stages[target]/'.worker.lock').open('a+b') as lock:
    lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    try:sys.argv=[target];runpy.run_module('lfminquiry.'+target,run_name='__main__')
    finally:lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
