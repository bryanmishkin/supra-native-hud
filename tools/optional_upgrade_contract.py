"""Offline review candidate against public 2.2.0 / installed 2.4.6.

Native decoded-handler coexistence is tested; real service scheduling and
target helper lifecycle are not. The packaged CLI must refuse target execution.
"""
from rpm_display_upgrade_contract import installed_contract as previous_contract, CANDIDATES as INSTALLED
FORMAT='supra-optional-review-upgrade-1'
VERSION='2.4.7-optional-isolation'
PUBLIC_VERSION='next-2.2-candidate'
REVISION='rpm-display-installed-20261211'
GATES=['native-DSI-client-startup-and-shared-service-progress','QNX-helper-exec-snapshot-and-cleanup']
CANDIDATES={
 'supra-resident-qnx':INSTALLED['supra-resident-qnx'],
 'supra-standalone-parked-qnx':'aaebb74520324b37d2e915d42d0a8bc0e87f53d3ca9ae636f4aa0247524ae250',
}
def installed_contract():
 hashes,paths=previous_contract();hashes=dict(hashes);hashes.update(INSTALLED);return hashes,paths
