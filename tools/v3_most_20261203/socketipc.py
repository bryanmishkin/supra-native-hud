"""Offline SocketIPC framing, with no network access or guessed resynchronization.

The 28-byte layout and four-byte alignment are verified against native RX
185ac4/185140, not just TX. Variant value is the same union word sometimes
called control; hdrTag/client_id is a different field. Bounds are observer
policy, not a claim that the native implementation enforces these limits.
"""
import argparse
import json
import struct
from pathlib import Path


def encode(body=b'', *, tx_type=0, var_tag=0, var_val=0, destination=0x1000,
           source=0x1001, fblock=2, instance=0, function=0xa01, operation=12,
           client_id=0, padding=None):
    header = struct.pack('<IIIHHBBHBBHI', tx_type, var_tag, var_val,
                         destination, source, fblock, instance, function,
                         operation, 0, 0, client_id)
    length = len(header)+len(body)
    pad = bytes((-length) % 4) if padding is None else padding
    assert len(pad) == (-length) % 4
    return struct.pack('<I', length)+header+body+pad


class Decoder:
    """One direction/connection, starting only at a known record boundary.

    emit is synchronous so the caller can impose a file/record budget. A loss,
    malformed length, or budget stop permanently closes this decoder. Metadata
    carries original packet/chunk provenance, not invented on-wire timestamps.
    """
    def __init__(self, emit, direction, category, max_record=65536,
                 max_payload=4096, max_records=65536):
        self.emit, self.direction, self.category = emit, direction, category
        self.max_record, self.max_payload, self.max_records = max_record, max_payload, max_records
        self.buffer = bytearray()
        self.parts = []
        self.offset = 0
        self.closed = False
        self.registry = {}
        self.stats = dict(records=0, bytes=0, decode_errors=0, truncated_records=0,
                          truncated_payloads=0, dropped_records=0, lost_bytes=0,
                          nonzero_padding=0)

    def event(self, kind, **fields):
        self.emit(dict(kind=kind, direction=self.direction,
                       evidence_category=self.category, **fields))

    def stop(self, reason, lost_bytes=0):
        if not self.closed:
            self.closed = True
            self.stats['decode_errors'] += 1
            self.stats['lost_bytes'] += lost_bytes
            self.event('decode_error', reason=reason, offset=self.offset,
                       pending_bytes=len(self.buffer), lost_bytes=lost_bytes)

    def feed(self, data, provenance=None):
        if self.closed:
            self.stats['lost_bytes'] += len(data)
            return
        # Feed may contain many records but retained incomplete state is bounded.
        pos = 0
        while pos < len(data) and not self.closed:
            take = min(len(data)-pos, self.max_record+8-len(self.buffer))
            if take <= 0:
                self.stop('buffer_bound'); break
            self.buffer.extend(data[pos:pos+take])
            self.parts.append([take, provenance or {}, pos])
            pos += take
            while len(self.buffer) >= 4 and not self.closed:
                length, = struct.unpack_from('<I', self.buffer)
                if length < 28 or length > self.max_record:
                    self.stop('invalid_record_length:'+str(length)); break
                total = 4+length+(-length)%4
                if len(self.buffer) < total:
                    break
                if self.stats['records'] >= self.max_records:
                    self.stats['dropped_records'] += 1
                    self.stop('record_budget'); break
                raw = bytes(self.buffer[:total]); del self.buffer[:total]
                refs, need = [], total
                while need:
                    count, meta, skipped = self.parts[0]
                    used = min(count, need)
                    refs.append(dict(meta, bytes=used, chunk_skip=skipped)); need -= used
                    if used == count: self.parts.pop(0)
                    else:
                        self.parts[0][0] -= used
                        self.parts[0][2] += used
                tx, tag, val, dst, src, fb, inst, fun, op, _, _, cid = struct.unpack_from('<IIIHHBBHBBHI', raw, 4)
                payload = raw[32:4+length]; pad = raw[4+length:]
                omitted = max(0, len(payload)-self.max_payload)
                self.stats['records'] += 1; self.stats['bytes'] += total
                self.stats['truncated_payloads'] += bool(omitted)
                self.stats['nonzero_padding'] += bool(any(pad))
                self.event('record', ordinal=self.stats['records'], offset=self.offset,
                    length=length, wire_length=total, padding_hex=pad.hex(),
                    raw_hex=raw.hex(), tx_type=tx, var_tag=tag, var_val=val,
                    control_union_word=val, source=src, destination=dst,
                    fblock=fb, instance=inst, function=fun, operation=op,
                    client_id=cid, payload_hex=payload[:self.max_payload].hex(),
                    payload_length=len(payload), payload_omitted_bytes=omitted,
                    provenance=refs)
                self.offset += total
                if (fb, inst, fun, op) == (2, 0, 0xa01, 12):
                    if not payload or len(payload) % 4:
                        self.event('registry_status_ignored', reason='empty' if not payload else 'unaligned',
                                   record=self.stats['records'])
                    else:
                        rows = [dict(destination=int.from_bytes(payload[p:p+2], 'big'),
                                     fblock=payload[p+2], instance=payload[p+3])
                                for p in range(0,len(payload),4)]
                        new = {(r['fblock'],r['instance']):r['destination'] for r in rows}
                        changes = [dict(fblock=k[0],instance=k[1],before=self.registry.get(k),after=new.get(k))
                                   for k in sorted(self.registry.keys()|new.keys()) if self.registry.get(k)!=new.get(k)]
                        self.event('registry_snapshot', record=self.stats['records'], rows=rows,
                                   semantics='unfiltered wire A01 snapshot; not proof of native removal')
                        self.event('registry_snapshot_difference', record=self.stats['records'], changes=changes)
                        self.registry = new
        if self.closed and pos < len(data): self.stats['lost_bytes'] += len(data)-pos

    def finish(self):
        if self.buffer:
            self.stats['truncated_records'] += 1
            self.event('truncation', offset=self.offset, pending_hex=bytes(self.buffer).hex())
        self.closed = True
        self.event('decoder_summary', **self.stats)
        return self.stats


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('input', type=Path, help='Ordered raw stream beginning at a proven record boundary')
    p.add_argument('--out', required=True, type=Path)
    p.add_argument('--direction', required=True)
    p.add_argument('--category', required=True, choices=['original_capture','historical_snapshot_reencoded','synthetic_control'])
    p.add_argument('--boundary-proven', action='store_true', required=True)
    a = p.parse_args()
    if a.input.resolve() == a.out.resolve(): p.error('Output must differ from original input')
    with a.out.open('x') as out, a.input.open('rb') as inp:
        d = Decoder(lambda row:out.write(json.dumps(row)+'\n'),a.direction,a.category)
        while chunk := inp.read(4096): d.feed(chunk,dict(input=str(a.input)))
        d.finish()
