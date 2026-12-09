"""Exact9December restored public2.1 candidate; no target I/O."""
from verify_installed_v231_baseline import contract as previous, CANDIDATE_WORKER

CORRECTED_WORKER='bd2fa99f857aa9d0481dc88326843a6875de8929b829d3d2fa9293602fab9488'

def contract():
    hashes,paths=previous();hashes=dict(hashes)
    hashes['supra-standalone-parked-qnx']=CANDIDATE_WORKER
    return hashes,paths
