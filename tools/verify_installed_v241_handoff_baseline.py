"""Reference car after the 9 December handoff repair; no vehicle I/O.

Keep the released v2.1.0 contract immutable. Future upgrades must preserve
these two repaired components unless an explicitly reviewed replacement does
so; the earlier Ramp kit targets the previous supervisor/hook baseline.
"""
from verify_installed_v241_baseline import contract as previous
from prepare_handoff_recovery import CANDIDATES
REVISION = 'handoff-20261209'
PRESERVED = dict(CANDIDATES)

def contract():
    hashes, paths = previous()
    hashes = dict(hashes)
    hashes.update(CANDIDATES)
    return hashes, paths
