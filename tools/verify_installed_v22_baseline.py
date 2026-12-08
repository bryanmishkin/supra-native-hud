"""Exact V2.2 pair installed and restart-verified 7 December; fresh preflight required."""
from verify_current_v1_test_baseline import contract as v1_contract
INSTALLED = {
 'supra-resident-qnx': 'f76b574e56faf454dd188b53831026a69a056c51f31e31f548e6ab8900bc41ea',
 'supra-standalone-parked-qnx': 'df04b7f9969f571f669c85bed937f19c76f5edfcf3d24b321ca689f5e234b23f',
}
def contract():
 hashes,paths=v1_contract();hashes=dict(hashes);hashes.update(INSTALLED)
 return hashes,paths
