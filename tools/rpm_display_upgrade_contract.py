"""Pinned offline correction against the verified 11 December installation."""
from verify_installed_minimal_baseline import contract as older_contract
from organized_upgrade_contract import CANDIDATES as INSTALLED
FORMAT='supra-rpm-display-upgrade-1'
VERSION='2.4.6-rpm-display'
PUBLIC_VERSION='2.2.0-candidate'
BASELINE_VERSION='2.4.5-recovery-menu'
REVISION='organized-recovery-20261211'
CANDIDATES={
 'supra-resident-qnx':'6f7b5ee088ba77a5099eb0115a6b1f69abeabdafdd30549d7a73289bc5046b0b',
 'supra-standalone-parked-qnx':'ba0eb7a7d5331a8a81a9f2f59ac6c7dcf520dfc04b2662a326b677fc3a8add0a',
}
def installed_contract():
 hashes,paths=older_contract();hashes=dict(hashes);hashes.update(INSTALLED);return hashes,paths
