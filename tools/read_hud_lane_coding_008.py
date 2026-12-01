#!/usr/bin/env python3
"""Read exact-008 coding area3000 once after identity checks; default is offline.

This compares the HUD-lane availability bit with the emulator. It is not a
rendering test. No session change, coding write, reset, V1 pause or file change
on the vehicle. Negative replies are retained without escalation.
"""
import argparse
import datetime
import hashlib
import ipaddress
import json
import socket
import struct
import sys
import time
from pathlib import Path
from capture_receiver_identity import exact

IDENTITY = {
    bytes.fromhex('22f197'): '9dc9443dd68d889b70cab73b6713e1a5e244525e1df41fc2e08ba7bac4830809',
    bytes.fromhex('22f101'): '4406c00b629b281dba5556e98dee448fafbf368a51e8556f99063efb03259af4',
}
READ = bytes.fromhex('223000')
ALLOWED = frozenset((*IDENTITY, READ))


def decode(reply):
    if len(reply)==3 and reply[:2]==b'\x7f\x22':
        return {'status':'negative','nrc':f'{reply[2]:02x}',
                'next':'Retain response; no session change or write.'}
    if len(reply)!=147 or reply[:3]!=bytes.fromhex('623000'):
        raise ValueError('Unexpected coding3000 response/length; do not infer configuration')
    value=reply[3+0x25]
    return {'status':'positive','coding_bytes':len(reply)-3,
            'byte_25':f'{value:02x}', 'native_hud_lane_availability_bit':bool(value&0x40),
            'scope':'Matches the isolated008 publisher predicate, not proof that a lane widget renders or accepts arbitrary artwork.',
            'custom_upload_established':False,'full_area_rendering_established':False}


def trial(exchange):
    for req,digest in IDENTITY.items():
        reply=exchange(req)
        if hashlib.sha256(reply).hexdigest()!=digest:
            raise ValueError('Receiver identity mismatch; coding read not sent')
    reply=exchange(READ)
    return {'response_hex':reply.hex(),**decode(reply)}


def exchange(gateway,source,interface,req,journal):
    if req not in ALLOWED:raise ValueError('Outside fixed three-read allowlist')
    journal('request',request=req.hex())
    with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as sock:
        sock.settimeout(2)
        if interface:
            if sys.platform!='darwin':raise ValueError('Interface binding requires macOS')
            sock.setsockopt(socket.IPPROTO_IP,25,socket.if_nametoindex(interface))
        sock.bind((source,0));sock.connect((gateway,6801))
        sock.sendall(struct.pack('>IHBB',len(req)+2,1,0xf4,0x60)+req)
        deadline=time.monotonic()+5
        for _ in range(64):
            size,kind=struct.unpack('>IH',exact(sock,6,deadline))
            if size>65536:raise ValueError('Oversized HSFZ frame')
            data=exact(sock,size,deadline);journal('frame',kind=kind,payload=data.hex())
            if kind==0x12:
                sock.sendall(struct.pack('>IHBB',2,0x13,0,0xf4));continue
            if kind!=1 or data[:2]!=b'\x60\xf4':continue
            reply=data[2:]
            if reply==b'\x7f\x22\x78':continue
            if reply[:2]==b'\x7f\x22' or reply[:3]==b'\x62'+req[1:]:return reply
        raise TimeoutError('Frame budget exhausted')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--execute',action='store_true')
    p.add_argument('--parked-displays-normal',action='store_true')
    p.add_argument('--gateway');p.add_argument('--source-ip');p.add_argument('--interface')
    p.add_argument('--output',type=Path);a=p.parse_args()
    plan={'reads':[x.hex() for x in (*IDENTITY,READ)],'ecu':'60','default_network':False,
          'scope':'Read-only comparison of vehicle coding3000 byte25 bit6 with emulator lane availability',
          'v1_action':'Leave installed V1 running and unchanged',
          'failure':'Stop; no retry, session change, security access, write or reset',
          'interpretation':'Bit6 supplies the native lane-availability predicate. No automatic configuration or display change; full-area rendering remains unproved.'}
    if not a.execute:print(json.dumps(plan,indent=2));return
    if not all((a.gateway,a.source_ip,a.output,a.parked_displays_normal)):
        p.error('Explicit addresses, new output directory and parked/normal-display confirmation required')
    ipaddress.IPv4Address(a.gateway);ipaddress.IPv4Address(a.source_ip)
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'plan.json').write_text(json.dumps(plan,indent=2)+'\n')
    with (a.output/'journal.jsonl').open('x') as f:
        def journal(event,**fields):
            f.write(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'event':event,**fields})+'\n');f.flush()
        try:
            result=trial(lambda req:exchange(a.gateway,a.source_ip,a.interface,req,journal))
            (a.output/'result.json').write_text(json.dumps(result,indent=2)+'\n')
            print(json.dumps(result,indent=2))
        except BaseException as e:
            journal('stopped',error=str(e));raise

if __name__=='__main__':main()
