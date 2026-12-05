#!/usr/bin/env python3
"""Verify the candidate against pinned diagnostic-description source files."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from manual_gear_diagnostics import decode

PINS={'dme8ff_r.md':'355187da66c9590a1a2b4cb79ebeb20612fd4ec982f964e52a547e62fdd034e2',
      'dme_bx80.md':'c2131871ae8bb6206d4fe9db36343beb84eccd575268a3d630caf1c72a14e878'}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('directory',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    sources={}
    for name,sha in PINS.items():
        data=(a.directory/name).read_bytes();assert hashlib.sha256(data).hexdigest()==sha
        sources[name]=data.decode()
    row=next(l for l in sources['dme8ff_r.md'].splitlines() if l.startswith('| I_GANGSENS_GANGINFO |'))
    cells=[x.strip() for x in row.strip('|').split('|')]
    assert cells[1]=='0x5940' and cells[5]=='GbxPos_numLvrPos'
    assert cells[7]=='unsigned char' and '22' in cells[13].split(';')
    row=next(l for l in sources['dme_bx80.md'].splitlines() if l.startswith('| STAT_SCHALTHBLPOS_WERT |'))
    assert 'A2L-NAME=GbxPos_numLvrPos' in row
    controls=[]
    for name,bits in re.findall(r'(N_56|N_34|N_R12|[R1-6]_engaged|[R1-6]_syn) ([01]{8})',row):
        raw=int(bits,2);result=decode(bytes((0x62,0x59,0x40,raw)))
        expected='neutral_gate' if name.startswith('N_') else 'engaged' if name.endswith('engaged') else 'synchronizing'
        assert result['status']==expected
        assert result['candidate_gear']==('N' if name.startswith('N_') else name[0])
        controls.append(dict(source_case=name,raw=raw,result=result))
    assert len(controls)==17
    result=dict(source_hashes=PINS,request='225940',data_bytes=1,
                source_named_field='GbxPos_numLvrPos',source_cases=controls,
                exact_installed_dme_definition_match=False,original_supra_reply_available=False)
    with a.output.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print('Pinned5940 field/type/read operation and17 independently parsed sensor cases pass; vehicle applicability remains unverified.')
if __name__=='__main__':main()
