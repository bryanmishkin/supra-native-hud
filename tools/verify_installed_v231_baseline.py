"""Exact installed public2.0.1/internal2.3.1. No target I/O."""
from verify_installed_v23_baseline import contract as v23_contract

WORKER = '9e76ee379ebd3b189bf554b00fe2b0351cebf988d314a7614e100bdd3b815bf6'
CANDIDATE_WORKER = '0e2cf7dadc91ddc6b192b500f9f062ea4b8204f0cd763d4e38f54377a4ec862a'

def contract():
 hashes,paths=v23_contract();hashes=dict(hashes)
 hashes['supra-standalone-parked-qnx']=WORKER
 return hashes,paths
