"""Pinned 2.2-only worker correction; menus and supervisor remain exact."""
from rpm_display_upgrade_contract import CANDIDATES as INSTALLED, installed_contract as previous_contract
FORMAT='supra-frame-stability-upgrade-1'
VERSION='2.4.6-frame-stability'
PUBLIC_VERSION='2.2.1-candidate'
BASELINE_VERSION='2.4.6-rpm-display'
PUBLIC_BASELINE='2.2.0'
REVISION='rpm-display-20261211'
CANDIDATES=dict(INSTALLED, **{'supra-standalone-parked-qnx':'c800d660d5fb695ebfd4f0784e61d9b6ba909359a1310b689464af34e410a9eb'})
def installed_contract():
 hashes,paths=previous_contract();hashes=dict(hashes);hashes.update(INSTALLED);return hashes,paths
