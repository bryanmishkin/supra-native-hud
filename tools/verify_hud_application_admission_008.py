#!/usr/bin/env python3
"""Execute exact008 application admission offline with synthetic service state.

No network operations or firmware changes. Response serialization is observed
at a synthetic virtual-method boundary; it is not network admission proof.
"""
import argparse
import hashlib
import json
from pathlib import Path

from unicorn import UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_PC, UC_ARM_REG_LR, UC_ARM_REG_R1
from verify_hud_perf_resource_008 import Resource
from verify_hud_asset_package_008 import SHA

SERVICE, APP, REQUEST, RESPONSE = 0x3009000, 0x3010000, 0x3040000, 0x3050000
DESCRIPTOR, SERIALIZER, VTABLE, OBSERVER = 0x3060000, 0x3070000, 0x3080000, 0x3090000


class Admission(Resource):
    def __init__(self, code):
        self.serialized = []
        self.binding_writes = []
        super().__init__(code)
        self.u.hook_add(UC_HOOK_MEM_WRITE, self.watch)

    def watch(self, uc, access, address, size, value, data):
        if address < SERVICE + 0x64 and address + size > SERVICE + 0x60:
            self.binding_writes.append(dict(pc=hex(uc.reg_read(UC_ARM_REG_PC)), value=value))

    def hook(self, uc, address, size, data):
        if address == OBSERVER:
            self.serialized.append(uc.reg_read(UC_ARM_REG_R1))
            uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))
        else:
            super().hook(uc, address, size, data)


def verify(image, output):
    code = image.read_bytes()
    assert hashlib.sha256(code).hexdigest() == SHA
    cases = []
    for service_name in ('BMW.IC.Guidance', 'BMW.HMI.Roadbook'):
        for requested_name, application, vendor, version, present in (
            (service_name, 'OfflinePerf', 'OfflineFixture', 1, True),
            (service_name, 'AlternateArtwork', 'AlternateFixture', 1, True),
            ('OfflineCustomHud', 'OfflinePerf', 'OfflineFixture', 1, True),
            (service_name, 'OfflinePerf', 'OfflineFixture', 2, True),
            (service_name, 'OfflinePerf', 'OfflineFixture', 1, False),
        ):
            n = Admission(code)
            n.u.mem_write(SERVICE + 6, service_name.encode('utf-16-le') + b'\0\0')
            n.words(SERVICE + 0x60, APP if present else 0)
            n.words(SERVICE + 0x68, SERIALIZER)
            n.words(APP + 0x104, 1, 0, 0)
            n.words(APP + 0x110, DESCRIPTOR)
            n.words(DESCRIPTOR + 0xf8, 200)
            n.words(SERIALIZER, VTABLE)
            n.words(VTABLE + 0x14, OBSERVER)
            for offset, value in ((4, requested_name), (0x130, application), (0x25c, vendor)):
                n.u.mem_write(REQUEST + offset, value.encode('utf-16-be') + b'\0\0')
            n.words(REQUEST + 0x38c, version, 0, 0)
            result = n.call(0x1a98e3, SERVICE, RESPONSE, REQUEST)[0]
            expected = 1 if not present or requested_name != service_name else (0x22 if version != 1 else 0)
            assert result == expected, (result, expected)
            assert n.word(SERVICE + 0x60) == (APP if present else 0)
            assert not n.binding_writes
            assert n.serialized == ([DESCRIPTOR] if expected == 0 else [])
            assert n.word(RESPONSE + 4) == (200 if expected == 0 else 0)
            cases.append(dict(service=service_name, requested_profile=requested_name,
                              application=application, vendor=vendor, version=version,
                              application_present=present, result=result,
                              binding_writes=n.binding_writes,
                              descriptor_serializations=len(n.serialized), intercepts=dict(n.intercepts)))
    binding_cases = []
    for name in ('BMW.IC.Guidance', 'BMW.HMI.Roadbook'):
        n = Admission(code)
        n.u.mem_write(APP + 8, len(name).to_bytes(2, 'little') + name.encode('utf-16-le') + b'\0\0')
        n.words(APP + 0x110, DESCRIPTOR)
        n.words(DESCRIPTOR + 0xf8, 200)
        assert n.call(0x1a9859, SERVICE, APP)[0] == 1
        assert n.word(SERVICE + 0x60) == APP
        assert n.word(SERVICE + 0x5c) == 200
        assert len(n.binding_writes) == 1
        assert bytes(n.u.mem_read(SERVICE + 6, len(name) * 2)) == name.encode('utf-16-le')
        assert n.call(0x1a9859, SERVICE, APP + 0x2000)[0] == 0
        assert n.word(SERVICE + 0x60) == APP
        assert len(n.binding_writes) == 1
        binding_cases.append(dict(profile=name, initial_bind=1, second_bind=0,
                                  writes=n.binding_writes, handle=200))
    report = dict(passed=True, image_sha256=SHA, handler='0x1a98e2', cases=cases,
                  startup_binding_handler='0x1a9858', binding_cases=binding_cases,
                  limits='Synthetic preconfigured service, application version, descriptor, serializer vtable and decoded request. Native profile-name comparison, string conversion, version check, activation, handle retrieval and cleanup of temporary objects execute. TLS/allocation/logging use inherited fixture adapters; response serialization is intercepted. No live service discovery, network deserializer, application constructor, pre-existing-session reset, rendering, or transitive callee completeness claimed. No V1 or receiver instruction changes. Changing the two client identity strings in these cases does not replace the prebound application.')
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + '\n')
    print(f'PASS: {len(cases)} native application-admission cases and {len(binding_cases)} bind/rebind cases')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--image', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    verify(a.image, a.output)
