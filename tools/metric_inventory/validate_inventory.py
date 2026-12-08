#!/usr/bin/env python3
"""Validate the offline telemetry inventory. No vehicle or network operations."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data' / 'telemetry'

def require(condition, message):
    if not condition:
        raise ValueError(message)

def main():
    inventory = json.loads((DATA / 'reference-inventory-2026-12-08.json').read_text())
    manifest = json.loads((DATA / 'qualification-manifest-2026-12-08.json').read_text())
    expected_page = 0
    all_ids = []
    for i, page in enumerate(inventory['support_pages']):
        reply = bytes.fromhex(page['reply'])
        require(len(reply)==6 and reply[0]==0x41 and reply[1]==expected_page, 'Malformed support reply or broken continuation order')
        word = int.from_bytes(reply[2:], 'big')
        ids = [reply[1]+offset for offset in range(1,33) if word & (1 << (32-offset))]
        require([f'{pid:02X}' for pid in ids]==page['supported'], 'Stored PID list differs from independently decoded bits')
        all_ids += ids
        if word & 1:
            expected_page += 32
        else:
            expected_page = None
            require(i==len(inventory['support_pages'])-1, 'Read beyond terminal support page')
    require(expected_page is None, 'Missing advertised continuation page')
    data_ids = {f'{pid:02X}' for pid in all_ids if pid%32}
    require(len(all_ids)==52 and len(data_ids)==47, 'Unexpected support-map accounting')
    require(not data_ids.intersection({'08','09','10','52','5E','A4'}), 'Unadvertised route accidentally marked supported')
    standard=inventory['standard_pids']
    require({r['pid'] for r in standard}==data_ids and len(standard)==47, 'Standard PID list is missing or duplicates entries')
    decoded={
      '05':lambda b:b[0]-40,
      '0C':lambda b:int.from_bytes(b,'big')/4,
      '0D':lambda b:b[0],
      '33':lambda b:b[0],
      '42':lambda b:int.from_bytes(b,'big')/1000,
      '5C':lambda b:b[0]-40,
    }
    sampled=set()
    for row in standard:
        require(row['production_selectable'] is False, 'Catalog must not turn a new row into a production selection')
        require(row['formula_is_non_executable_summary'] is True and row['reference_signals'], 'Missing reference decode metadata or summary boundary')
        if row['raw_reply']:
            reply=bytes.fromhex(row['raw_reply'])
            require(reply[0]==0x41 and reply[1]==int(row['pid'],16), 'Sample reply belongs to wrong PID')
            value=decoded[row['pid']](reply[2:])
            require(abs(value-row['observed_value'])<1e-9, 'Documented sample decode differs from independent formula')
            sampled.add(row['pid'])
    require(sampled==set(decoded), 'Expected six positive samples')
    with (DATA/'standard-pids-2026-12-08.csv').open(encoding='utf-8-sig',newline='') as f:
        csv_rows=list(csv.DictReader(f))
    require({r['pid'] for r in csv_rows}==data_ids and len(csv_rows)==47, 'CSV does not match full PID inventory')
    require(len(inventory['confirmed_metrics'])==10, 'Confirmed practical metric count differs')
    metric_ids={m['metric_id'] for m in inventory['confirmed_metrics']}
    require(set(inventory['feature_spec']['defaults']).issubset(metric_ids), 'Default references missing metric')
    require(len(set(inventory['feature_spec']['defaults']))==5, 'Expected five distinct default metric positions')
    candidates=inventory['candidate_metrics']
    require(len(candidates)==len({m['metric_id'] for m in candidates}), 'Duplicate candidate IDs')
    for row in candidates:
        require(not row.get('production_selectable',False), 'Unqualified discovery row promoted to selector')
        if row['metric_id'].startswith('obdb:'):
            require('source_format' in row and 'source_debug_filter' in row and 'source_signal_id' in row, 'Lost source format/profile metadata')
        if row['metric_id'].startswith('idrive:'):
            require('reference_definition' in row, 'Lost iDrive definition details')
        if row['metric_id'].startswith('dme8ff_r_'):
            require(row['decoder']['approved_for_runtime'] is False, 'Reference SGBD decoder incorrectly approved')
    requests=manifest['requests']
    require(len(requests)==41 and {r['pid'] for r in requests}==data_ids-sampled, 'Qualification manifest differs from supported unsampled set')
    require(all(r['service']=='01' for r in requests), 'Unexpected service in ordinary-read manifest')
    require(inventory['scope']['new_vehicle_queries_executed'] is False and inventory['scope']['runtime_selector_implemented'] is False, 'Inventory scope boundary changed')
    print(json.dumps({'result':'PASS','advertised_standard_pids':47,'sample_decodes_checked':6,'unsampled_manifest_requests':41,'confirmed_metrics':10,'source_candidate_rows':len(candidates),'vehicle_operations':0},indent=2))

if __name__=='__main__':main()
