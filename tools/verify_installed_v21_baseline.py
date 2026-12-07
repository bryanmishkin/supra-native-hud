"""Exact repaired V2.1 pair, verified 7 December; fresh preflight still required."""
from verify_current_v1_test_baseline import contract as v1_contract
INSTALLED = {'supra-resident-qnx': 'c7f671c403f5ad54a6005a581ed8d70ad7f1382645b852d926c783c30f340d08', 'supra-standalone-parked-qnx': '7001ed540800c980cdb5d404d69106909fc8c92bd17f94ae6f0fa8313f34663f'}
def contract():
 hashes,paths=v1_contract();hashes=dict(hashes);hashes.update(INSTALLED)
 return hashes,paths
