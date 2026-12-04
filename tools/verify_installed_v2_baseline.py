"""Pinned 4 December installed V2, not a fresh vehicle identity check."""
from verify_current_v1_test_baseline import contract as v1_contract
INSTALLED = {
 'supra-resident-qnx':'9447b9fe9a42e18561d36d7eec37999747cca04ae551c40d42e3ce64b0e383c2',
 'supra-standalone-parked-qnx':'232ee63db8fe5980abdfa96e387836636207bbe5fca8884379d3f75e977306d0',
}
def contract():
 hashes,paths=v1_contract();hashes=dict(hashes);hashes.update(INSTALLED)
 return hashes,paths
