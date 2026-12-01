#!/usr/bin/env python3
"""Execute exact-008 resource predicates and unsupported-upload rejection.

Offline synthetic service objects; no network, vehicle, or firmware changes.
"""
import argparse
import hashlib
import json
from pathlib import Path
from unicorn import UC_HOOK_CODE
from verify_hud_asset_package_008 import Native, SHA
from verify_hud_perf_resource_008 import Resource, SERVICE, APP, ARGS


def verify(image):
    code = image.read_bytes()
    if hashlib.sha256(code).hexdigest() != SHA:
        raise ValueError('Requires exact receiver008 image')
    results = []
    for name, vtable, predicate, expected in (
        ('GuidanceApplication', 0x619cc0, 0x2bb14d, [1, 2, 3, 7]),
        ('ListApplication', 0x61a32c, 0x2bbd19, [1, 3, 7, 10]),
    ):
        n = Native(code)
        assert n.word(vtable + 0x34) == predicate
        inputs = list(range(256)) + [256, 65535, 0xffffffff]
        accepted = [t for t in inputs if n.call(predicate, 0, t)[0]]
        assert accepted == expected and not n.intercepts
        service = Resource(code)
        service.words(APP, vtable)
        service.words(APP + 0x110, 0x3020000)  # logging context only
        service.u.mem_write(SERVICE + 0x58, b'\1')
        service.words(SERVICE + 0x5c, 100, APP)
        service.words(SERVICE + 0x68, 0x3030000)
        loader_calls = []
        def observe(cpu, address, size, data):
            if address in (0x2bc4a6, 0x2b9f88):
                loader_calls.append(hex(address))
        service.u.hook_add(UC_HOOK_CODE, observe)
        rejected = []
        for resource_type in range(12):
            if resource_type in accepted:
                continue
            service.words(ARGS, 100, (resource_type << 24) | 8, resource_type)
            status = service.call(0x1a9be3, SERVICE, ARGS, ARGS+4, ARGS+8)[0]
            assert status == 0x28
            rejected.append({'resource_type': resource_type, 'status': status})
        assert not loader_calls
        results.append(dict(application=name, vtable=hex(vtable), predicate=hex(predicate),
                            predicate_inputs=len(inputs), accepted=accepted,
                            upload_rejections=rejected, loader_calls=loader_calls,
                            handler_intercepts=dict(service.intercepts)))
    return dict(image_sha256=SHA, applications=results,
                scope='Native predicates and decoded-request handler rejection with synthetic connected service objects. Only logging intercepted in rejection cases. No packet deserialization, accepted upload, resource ownership, widget selection, GPU rendering, cleanup or vehicle execution is proved.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--image', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.image)
    args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
