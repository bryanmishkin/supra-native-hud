"""Exact reference-car installation recorded on 10 December; offline identity only."""
from verify_installed_v241_handoff_baseline import contract as previous
from minimal_upgrade_contract import CANDIDATES

REVISION = 'my-vehicle-20261210'


def contract():
    hashes, paths = previous()
    hashes = dict(hashes)
    hashes.update(CANDIDATES)
    return hashes, paths
