#!/usr/bin/env python3
"""Offline service01 qualification kit. Plan/replay only; never opens a vehicle socket.

transaction() is exercised with a loopback/socketpair peer by the tests. A future
car runner must supply the existing exclusively owned connection after log pull,
identity verification and HUD diagnostic yield. It is not a second HUD poller.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import time
from capture_receiver_identity import exact

ECU, TESTER = 0x12, 0xf4
PAGES = (0x00,0x20,0x40)
CANDIDATES = {0x04:('Calculated engine load','%'),0x0f:('Intake-air temperature','C'),
              0x11:('Throttle position','%'),0x49:('Accelerator pedal D','%'),0x4a:('Accelerator pedal E','%')}
CONTROLS = {0x05:('Coolant temperature','C'),0x0d:('Road speed','km/h'),
            0x33:('Atmospheric pressure','kPa'),0x42:('System voltage','V'),0x5c:('Oil temperature','C')}
ALLOWED = set(PAGES)|set(CANDIDATES)|set(CONTROLS)

def request(pid):
    if type(pid) is not int or pid not in ALLOWED:raise ValueError('Outside fixed service01 allowlist')
    return bytes((1,pid))

def supported(pages):
    result=set();expected=0
    for reply in pages:
        if expected is None or len(reply)!=6 or reply[:2]!=bytes((0x41,expected)):raise ValueError('Unordered/invalid support page')
        mask=int.from_bytes(reply[2:],'big')
        result.update(expected+i+1 for i in range(32) if mask & (1<<(31-i)))
        expected=expected+32 if mask&1 and expected<0x40 else None
    return result

def decode(pid,reply):
    request(pid)
    if len(reply)==3 and reply[:2]==b'\x7f\x01':return dict(status='negative',nrc=reply[2])
    length=6 if pid in PAGES else 4 if pid==0x42 else 3
    if len(reply)!=length or reply[:2]!=bytes((0x41,pid)):raise ValueError('Wrong PID/service/length')
    if pid in PAGES:return dict(status='support',mask=reply[2:].hex())
    value=reply[2]
    if pid in (5,15,0x5c):value-=40
    elif pid in (4,17,0x49,0x4a):value=value*100/255
    elif pid==0x42:value=int.from_bytes(reply[2:],'big')/1000
    name,unit=(CANDIDATES|CONTROLS)[pid]
    return dict(status='positive',name=name,value=value,unit=unit,
                qualification='candidate' if pid in CANDIDATES else 'previously_read_parked')

def transaction(sock,pid,deadline,events):
    payload=request(pid);wire=struct.pack('>IHBB',4,1,TESTER,ECU)+payload
    def record(direction,wire):events.append(dict(direction=direction,monotonic_ns=time.monotonic_ns(),wire_hex=wire.hex()))
    sock.settimeout(max(.001,deadline-time.monotonic()));sock.sendall(wire);record('tx',wire)
    for _ in range(24):
        header=exact(sock,6,deadline);n,kind=struct.unpack('>IH',header)
        if n>1024:record('rx',header);raise ValueError('Oversized record; body not consumed')
        body=exact(sock,n,deadline);record('rx',header+body)
        if kind in (0x40,0x41,0x42,0x43,0x44,0xff):raise ValueError('Gateway error')
        if kind==0x12:
            pong=struct.pack('>IHBB',2,0x13,0,TESTER);sock.sendall(pong);record('tx',pong);continue
        if kind!=1 or body[:2]!=bytes((ECU,TESTER)):continue
        reply=body[2:]
        if reply==b'\x7f\x01\x78':continue
        return decode(pid,reply),reply
    raise ValueError('Record count bound')

def plan():
    return dict(schema='supra-public21-diagnostic-plan-1',offline=True,mode='01',target='DME12',
        support_pages=[f'{x:02x}' for x in PAGES],
        candidates=[dict(pid=f'{pid:02x}',name=name,unit=unit) for pid,(name,unit) in CANDIDATES.items()],
        controls=[f'{pid:02x}' for pid in CONTROLS],max_samples_per_pid=10,max_total_seconds=30,
        per_request_deadline_ms=100,max_record_bytes=1024,max_records_per_request=24,
        prerequisites=['Separate authorization for parked-car collection','Pull surviving HUD logs first',
          'Exact current DME/HUD identity and health check','Exclusive diagnostic owner; production polling yielded',
          'Fresh chained support pages before any supported candidate read','Exclusive new evidence directory'],
        observations=['Original ordered TX/RX bytes, monotonic request/reply times and wall-clock anchor',
          'Engine-off pedal changes distinguish pedal from throttle; no assumption they move together',
          'Engine-running idle values when separately authorized; plausibility is not calibration',
          'No road/load maneuver required to qualify initial availability'],
        acceptance=['Strict PID/service/length/address and timing validation','Unsupported means skipped, not zero',
          'Every failed or late reply retained; late connection discarded before retry',
          'Pedal D and E kept separate until correlated; do not guess one physical pedal scale',
          'No candidate enters the released menu solely because its support bit is set'],
        limits=['No live runner enabled by this kit','No engine-to-photon measurement','No ECU configuration/session/reset commands'])

def replay(path):
    rows=json.loads(path.read_text())['reads'];pages=[];values=[];bits=set()
    for row in rows:
        req=bytes.fromhex(row['request']);reply=bytes.fromhex(row['reply'])
        if len(req)!=2 or req[0]!=1:raise ValueError('Unexpected request')
        pid=req[1]
        if pid not in ALLOWED:continue
        if pid in PAGES:
            pages.append(reply);bits=supported(pages)
        else:
            if pid not in bits:raise ValueError('Value lacks preceding support evidence')
            values.append(dict(pid=f'{pid:02x}',**decode(pid,reply)))
    return dict(input_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),source='retained_original_file',
        candidates=[dict(pid=f'{pid:02x}',advertised=pid in bits,value_observed=any(v['pid']==f'{pid:02x}' for v in values)) for pid in CANDIDATES],values=values,
        timing='Retained file has one local timestamp per read, insufficient to measure request/reply latency')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--replay',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    result=replay(a.replay) if a.replay else plan()
    with a.output.open('x') as out:json.dump(result,out,indent=2);out.write('\n')
