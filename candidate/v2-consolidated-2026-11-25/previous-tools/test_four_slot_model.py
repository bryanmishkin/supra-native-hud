#!/usr/bin/env python3
"""Offline-only model of two image banks. Extra slots are NOT authorized on car.
No sockets, live adapter, target worker or permission to upload to new slots.
"""
import argparse,copy,json,struct,hashlib
from pathlib import Path
from ric_road_list import decode,encode
from ric_resource import encode_bitmap_body,decode_resource_body
from ric_rle32 import encode_bgra,decode_bgra,swap_red_blue
from road_list_expansion_trial import profile_commands

class Fault(Exception):pass
class Peer:
    def __init__(self,fault=None,when='after',busy=None):
        self.fault=fault;self.when=when;self.resources={} if busy is None else {busy:b'FOREIGN'};self.active=();self.calls=[];self.frames=[];self.uncertain=False
    def call(self,op,rid=None,value=None):
        assert not self.uncertain,'no writes or queries after transport uncertainty'
        self.calls.append((op,rid));at=len(self.calls)==self.fault
        if at and self.when=='before':self.uncertain=True;raise Fault()
        if op=='check':out=rid in self.resources
        elif op=='upload':
            assert rid not in self.resources;info=decode_resource_body(value);assert info['resource_id']==rid and info['bitmap']['outer_identity_matches'];self.resources[rid]=value;out=None
        elif op=='bind':
            ids=tuple(x for e in decode(value)['entries'] for x in e['resources']);assert len(ids) in (0,2) and set(ids)<=set(self.resources)
            self.active=ids;self.frames.append(ids);out=None
        elif op=='remove':
            assert rid in self.resources and rid not in self.active;del self.resources[rid];out=None
        else:raise AssertionError(op)
        if at:self.uncertain=True;raise Fault()
        return out

def sequence(peer,profile,frames,slots,stop_after=None):
    setup,cleanup=profile_commands(profile,'wide_tail_64');base=decode(setup[4][1]);owned=set();current=();result={'completed':False,'clean':False,'owned_at_stop':[],'frames_acked':0}
    def graph(ids):
        d=copy.deepcopy(base)
        if ids:
            assert len(ids)==2
            for e,r in zip(d['entries'],ids):e['resources']=[r]
        else:d['entries']=[]
        return encode(d)
    try:
        for rid in slots:
            if peer.call('check',rid):raise ValueError('busy')
        for i,frame in enumerate(frames):
            bank=slots[2*(i%2):2*(i%2+1)]
            for rid,(w,pix) in zip(bank,frame):
                if peer.call('check',rid):raise ValueError('unexpected occupied slot')
                owned.add(rid);wire=encode_bgra(swap_red_blue(pix));peer.call('upload',rid,encode_bitmap_body(200,rid,1,[w,36],wire));assert peer.call('check',rid)
            # A SINGLE road-list change, not a proof of atomic GPU presentation.
            peer.call('bind',value=graph(bank));old=current;current=tuple(bank);result['frames_acked']+=1
            for rid in old:
                peer.call('remove',rid);assert not peer.call('check',rid);owned.remove(rid)
            if stop_after==i+1:break
        result['completed']=stop_after is None
        peer.call('bind',value=graph(()));current=()
        for rid in sorted(owned):peer.call('remove',rid);assert not peer.call('check',rid)
        owned.clear();result['clean']=True
    except (Fault,ValueError):pass
    result['owned_at_stop']=sorted(owned);return result

def main():
    p=argparse.ArgumentParser();p.add_argument('profile',type=Path);p.add_argument('fixtures',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
    frames=[];prof=a.profile.read_bytes();slots=tuple(range(0x01000006,0x0100000a))
    for i in range(4):frames.append([(150,(a.fixtures/f'68-{i:02d}-primary.bgra').read_bytes()),(68,(a.fixtures/f'68-{i:02d}-tail.bgra').read_bytes())])
    good=Peer();r=sequence(good,prof,frames,slots);assert r['completed'] and r['clean'] and not good.resources and good.frames==[slots[:2],slots[2:],slots[:2],slots[2:],()]
    count=len(good.calls);tested=0
    for i in range(1,count+1):
        for when in ('before','after'):
            q=Peer(i,when);r=sequence(q,prof,frames,slots);assert not r['clean'] and q.uncertain and len(q.calls)==i;tested+=1
    for rid in slots:
        q=Peer(busy=rid);r=sequence(q,prof,frames,slots);assert not r['completed'] and q.resources=={rid:b'FOREIGN'} and all(op=='check' for op,_ in q.calls)
    for i in range(1,5):
        q=Peer();r=sequence(q,prof,frames,slots,stop_after=i);assert r['clean'] and not r['completed'] and not q.resources and q.frames[-1]==()
    a.out.write_text(json.dumps(dict(scope='Offline transaction model only. No actual allocation, transport, release, rendering or runtime permission for extra slots. Uses actual road-list codec and captured profile, simplified fake receiver; full setup/cleanup and admission not modeled in this experiment.',paired_frames=4,graph_updates=5,loss_injection_cases=tested,occupied_cases=4,cooperative_stop_cases=4,extra_slot_live_admitted=False),indent=2)+'\n');print('PASS: four-slot MODEL, 4 pairs,',tested,'before/after failures, 4 busy, 4 stop cases; no vehicle authorization')
if __name__=='__main__':main()
