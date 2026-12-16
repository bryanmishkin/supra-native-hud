"""Separate offline stationary-trial qualification from permanent installation.

This checks an evidence receipt and exact application identities. It never
connects to a target or grants permission for a vehicle session.
"""
import hashlib
import json

CHECKS = (
    'closed_serial_receiver_run', 'three_complete_sequences',
    'both_90_second_holds', 'continuous_visible_progress',
    'actual_120_second_guard', 'exact_two_display_restoration',
    'original_inputs_preserved', 'no_native_capture_or_supervision_failure',
    'repeated_fresh_boot',
)
TRIAL_PHASES = frozenset((
    'preflight', 'collect', 'collect-trial', 'stage', 'freeze', 'switch', 'menu-stage',
    'menu-activate', 'menu-rollback', 'activate-trial', 'rollback',
    'verify-candidate',
))


def validate_receipt(receipt, manifest, menu):
    def require(condition, message):
        if not condition:
            raise ValueError(message)
    require(receipt.get('schema') == 1, 'Unknown trial qualification format')
    require(receipt.get('scope') == 'offline-stationary-trial', 'Wrong qualification scope')
    require(receipt.get('checks') == dict.fromkeys(CHECKS, True), 'Incomplete receiver qualification')
    expected = dict(manifest['v2'])
    expected[manifest['helper']['name']] = manifest['helper']['sha256']
    require(receipt.get('runtime') == expected and receipt.get('menu') == menu,
            'Qualification does not match packaged applications')
    require(receipt.get('physical_transport_verified') is False and
            receipt.get('permanent_install_qualified') is False,
            'Offline receipt cannot establish physical or permanent acceptance')
    evidence = receipt.get('evidence')
    require(isinstance(evidence, dict) and len(evidence) >= 12,
            'Missing qualification evidence identities')
    require(all(isinstance(k, str) and not k.startswith('/') and '..' not in k.split('/') and
                isinstance(v, str) and len(v) == 64 and all(c in '0123456789abcdef' for c in v)
                for k, v in evidence.items()), 'Invalid evidence identity')


def require_execution_ready(kit, manifest, menu, phase):
    if manifest.get('installation_ready') is True:
        return 'permanent-install-qualified'
    if manifest.get('stationary_trial_ready') is not True:
        raise ValueError('Package qualification is incomplete; do not execute')
    if phase not in TRIAL_PHASES:
        raise ValueError('Only the bounded stationary trial is qualified; permanent activation is unavailable')
    path = kit / 'stationary-qualification.json'
    if path.is_symlink() or not path.is_file():
        raise ValueError('Missing regular stationary qualification receipt')
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != manifest.get('stationary_qualification_sha256'):
        raise ValueError('Stationary qualification receipt changed')
    validate_receipt(json.loads(data), manifest, menu)
    return 'bounded-stationary-trial-only'
