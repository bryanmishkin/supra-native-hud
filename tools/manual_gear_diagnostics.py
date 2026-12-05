#!/usr/bin/env python3
"""Bounded DME lever-sensor observation; default is an offline plan.

No writes, sessions, security access, resets or ECU/DID scanning. Uses the
existing HSFZ identity/pressure transport. Candidate support on this Supra is
unverified. This does not enable the installed HUD's gear mapping.
"""
import argparse
import datetime
import hashlib
import ipaddress
import json
from pathlib import Path
import socket
import struct
import sys
import time

from capture_receiver_identity import exact, decode_inventory

ECU, TESTER = 0x12, 0xf4
ALLOWED = (0xf101, 0xf197, 0x5940, 0x4150, 0x5881)
# Original ECU12 F101 reply, 2026-11-16. Not a fresh installed identity claim.
IDENTITY_SHA = 'ed2f4f5aa3d632b0de52b0ef08ccf83ed1dd1ae76169cd4e7f88a9753fa19339'
SOURCE = ('https://github.com/emdzej/ediabasx-docs-sgbd/blob/'
          'b644de8fbfbb4b207f57794e3c7894dc1dc58627/docs/sgbd/dme8ff_r.md')


def request(did):
    if did not in ALLOWED:
        raise ValueError('Outside fixed read-only allowlist')
    return b'\x22' + did.to_bytes(2, 'big')


def decode(reply):
    """Strict candidate5940 format only; do not guess a4150 variant layout."""
    result = dict(status='unrecognized', validated_vehicle_mapping=False)
    if len(reply) == 3 and reply[:2] == b'\x7f\x22':
        return dict(result, status='negative', nrc=reply[2])
    if len(reply) != 4 or reply[:3] != b'\x62\x59\x40':
        return result
    raw = reply[3]
    result.update(raw=raw, status='unknown')
    if raw == 0x3f:
        result['status'] = 'unlearned'
    elif raw in (0x03, 0x0c, 0x30):
        result.update(status='neutral_gate', candidate_gear='N')
    elif raw & 0x7f and not ((raw & 0x7f) & ((raw & 0x7f)-1)):
        position = raw & 0x7f
        gear = 'R' if position == 0x40 else str(position.bit_length())
        result.update(status='engaged' if raw & 0x80 else 'synchronizing',
                      candidate_gear=gear)
    return result


def transaction(sock, did, deadline, row):
    """One outstanding read, absolute deadline, original ordered records retained."""
    req = request(did)
    wire = struct.pack('>IHBB', len(req)+2, 1, TESTER, ECU) + req
    row.update(request=req.hex(), frames=[], status='incomplete')
    row['frames'].append(dict(direction='tx', monotonic_ns=time.monotonic_ns(), wire_hex=wire.hex()))
    sock.settimeout(max(.001, deadline-time.monotonic()))
    sock.sendall(wire)
    for _ in range(32):
        header = exact(sock, 6, deadline)
        length, kind = struct.unpack('>IH', header)
        if length > 1024:
            row['frames'].append(dict(direction='rx', monotonic_ns=time.monotonic_ns(),
                                      wire_hex=header.hex(), rejected_length=length))
            raise ValueError('Oversized HSFZ record')
        data = exact(sock, length, deadline)
        row['frames'].append(dict(direction='rx', monotonic_ns=time.monotonic_ns(),
                                  wire_hex=(header+data).hex()))
        if kind == 0x12:
            pong = struct.pack('>IHBB', 2, 0x13, 0, TESTER)
            sock.sendall(pong)
            row['frames'].append(dict(direction='tx', monotonic_ns=time.monotonic_ns(),wire_hex=pong.hex()))
            continue
        if kind != 1 or data[:2] != bytes((ECU, TESTER)):
            continue
        reply = data[2:]
        if reply == b'\x7f\x22\x78':
            continue
        if reply.startswith(b'\x62'+req[1:]):
            row.update(status='positive', response_hex=reply.hex())
            if did == 0x5940:
                row['decoded_candidate'] = decode(reply)
            return reply
        if len(reply) == 3 and reply[:2] == b'\x7f\x22':
            row.update(status='negative', response_hex=reply.hex())
            return reply
    raise ValueError('HSFZ record limit')


def capture(gateway, source, interface, output, label, samples=10):
    if not 1 <= samples <= 20:
        raise ValueError('Sample bound is 1..20')
    ipaddress.IPv4Address(gateway); ipaddress.IPv4Address(source)
    if sys.platform != 'darwin' or not interface:
        raise ValueError('Requires explicit existing Mac ENET interface')
    index = socket.if_nametoindex(interface)
    output.mkdir(parents=True, exist_ok=False)
    # No connection occurs if the exclusive original evidence file cannot open.
    completed=False
    observed=0
    stop_reason='initialization_or_identity_failure'
    try:
        with (output/'records.jsonl').open('x') as log:
            end = time.monotonic()+20
            def query(did):
                row = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                           monotonic_ns=time.monotonic_ns(), ecu='12', held_label=label,
                           provenance='original_vehicle_observation')
                try:
                    # Separate connections prevent a late response to a failed request
                    # being misattributed to the next DID. The whole run stays bounded.
                    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                        s.setsockopt(socket.IPPROTO_IP, 25, index)
                        s.bind((source, 0))
                        deadline = min(end, time.monotonic()+1)
                        if deadline <= time.monotonic():
                            raise TimeoutError('Whole-run deadline')
                        s.settimeout(deadline-time.monotonic());s.connect((gateway,6801))
                        reply = transaction(s, did, deadline, row)
                        return reply
                except (OSError, ValueError) as e:
                    row.update(status='error', error=str(e))
                    return None
                finally:
                    log.write(json.dumps(row, sort_keys=True)+'\n');log.flush()
            identity = query(0xf101)
            if identity is None or hashlib.sha256(identity).hexdigest() != IDENTITY_SHA:
                raise ValueError('DME identity differs from retained baseline; no sensor requests sent')
            decode_inventory(identity)
            query(0xf197)
            query(0x4150)  # Retain whole raw response; table variants differ in width.
            query(0x5881)  # Cross-check raw internal gear only; no assumed mapping.
            for _ in range(samples):
                if time.monotonic() >= end:
                    stop_reason='whole_run_deadline'
                    break
                reply = query(0x5940)
                observed+=1
                if reply is None:
                    stop_reason='transport_failure';break
                if reply[:2] == b'\x7f\x22':
                    stop_reason='negative_sensor_response';break
                if len(reply)!=4:
                    stop_reason='unexpected_sensor_layout';break
                time.sleep(min(.1, max(0, end-time.monotonic())))
            else:
                stop_reason='requested_samples_finished'
        completed=True
    finally:
        data = (output/'records.jsonl').read_bytes()
        (output/'manifest.json').write_text(json.dumps(dict(sha256=hashlib.sha256(data).hexdigest(),
            bytes=len(data), source_definition=SOURCE, mapping_enabled=False,
            completed=completed, requested_sensor_reads=samples,
            observed_sensor_reads=observed, stop_reason=stop_reason,
            complete_sensor_window=(stop_reason=='requested_samples_finished')),indent=2)+'\n')



def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--decode', help='Offline UDS response hex; never opens a socket')
    p.add_argument('--execute', action='store_true')
    p.add_argument('--gateway');p.add_argument('--source-ip');p.add_argument('--interface')
    p.add_argument('--output',type=Path);p.add_argument('--held-label')
    p.add_argument('--samples',type=int,default=10)
    a=p.parse_args()
    if not 1 <= a.samples <= 20:p.error('Samples must be 1..20')
    if a.decode is not None:
        if a.execute:p.error('Offline decoding and capture are mutually exclusive')
        print(json.dumps(decode(bytes.fromhex(a.decode)),indent=2));return
    if not a.execute:
        print(json.dumps(dict(target='DME12', requests=[request(x).hex() for x in ALLOWED],
            source=SOURCE, samples=a.samples, vehicle_support='unverified',
            installed_mapping='unchanged and disabled',
            prerequisite='Separate authorized parked session, verified route and factory navigation yield to avoid concurrent boost polling',
            limits='20 seconds; 20 samples maximum; no DID sweep; stop on unsupported5940'),indent=2));return
    if not all((a.gateway,a.source_ip,a.interface,a.output,a.held_label)):
        p.error('Explicit verified gateway/source/interface, new output and held label required')
    capture(a.gateway,a.source_ip,a.interface,a.output,a.held_label,a.samples)


if __name__=='__main__':main()
