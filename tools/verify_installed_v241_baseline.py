"""Exact public 2.1.0 / internal 2.4.1 installed baseline; offline contract."""
from verify_installed_v24_baseline import contract as previous, CORRECTED_WORKER
RAMP_WORKER='a263da70d22038c13fa303006c5b3ce6eb1963e76efffaac3269b6a9a4c24786'
def contract():
    hashes,paths=previous();hashes=dict(hashes)
    hashes['supra-standalone-parked-qnx']=CORRECTED_WORKER
    return hashes,paths
