"""Pinned offline recovery-record/demand pair, exact Dec 16 installed baseline."""
from frame_stability_upgrade_contract import CANDIDATES as INSTALLED, installed_contract as previous_contract
FORMAT='supra-recovery-records-upgrade-1'
VERSION='2.4.6-recovery-records'
PUBLIC_VERSION='2.2.1-candidate'
BASELINE_VERSION='2.4.6-frame-stability'
PUBLIC_BASELINE='2.2.1-candidate'
REVISION='frame-stability-installed-20261216'
CANDIDATES={
 'supra-resident-qnx':'45e938cf5627737920c42dd7fd0d0b78bc8a7c1e330caeacc00decc3d03ec4b9',
 'supra-standalone-parked-qnx':'b0bc71bb756fae467c128fb233f42ffef6ab800756a34a12d40ff2d3d5cbca1f',
}
def installed_contract():
 hashes,paths=previous_contract();hashes=dict(hashes);hashes.update(INSTALLED);return hashes,paths
