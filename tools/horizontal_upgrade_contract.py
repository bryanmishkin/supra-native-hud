"""Exact horizontal-view candidate on the installed public 2.2 stability build."""
from rpm_display_upgrade_contract import installed_contract as previous_contract, CANDIDATES as INSTALLED

FORMAT='supra-horizontal-upgrade-1'
VERSION='2.4.7-horizontal'
PUBLIC_VERSION='2.3.0-candidate'
BASELINE_VERSION='2.4.6-rpm-display'
PUBLIC_BASELINE='2.2.0'
REVISION='rpm-display-20261211'
CANDIDATES={
 'supra-resident-qnx':INSTALLED['supra-resident-qnx'],
 'supra-standalone-parked-qnx':'2982e9fb110a8984c453f661d64c251dfcf37dd3d496c13e7779d1423a586ef8',
}

def installed_contract():
 hashes,paths=previous_contract();hashes=dict(hashes);hashes.update(INSTALLED);return hashes,paths
