"""Exact released2.0/internal2.3, freshly reverified8December. No target I/O."""
from verify_current_v1_test_baseline import contract as v1_contract
INSTALLED = {
 'supra-resident-qnx': 'bef7f6faff2c648566ac0959dc0c93a65a845d73ce3317793a85c5af0f2805af',
 'supra-standalone-parked-qnx': '2c1a79453e2f95b54aae26ca9fcea8097a1d9b2e5f4d64946e9db218f1cfef48',
}
def contract():
 hashes,paths=v1_contract();hashes=dict(hashes);hashes.update(INSTALLED)
 return hashes,paths
