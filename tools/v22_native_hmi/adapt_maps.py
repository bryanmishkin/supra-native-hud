#!/usr/bin/env python3
"""Rebuild exact native-to-host shader interfaces in a disposable emulator copy.

No firmware input is modified. The generated maps retain unsupported entries
with an explicit reason. Native instruction translation is supplied separately.
"""
import argparse, hashlib, importlib.util, json, re, struct
from pathlib import Path
from packing import primary_assignments, secondary_assignments, replace_main_initialization, register

HMI_SHA256 = 'fe770d1957fdfcd250d1f8cf7fba0e9a7c25e8c053e59f04f3274055fedda935'
# Hand-reconstructed host equations and native fragment-coordinate inputs need
# separate handling. Leave their existing, disclosed adapters unchanged.
RETAIN = {'e9f57a8ac80be45c': 'C10/UINT8 reconstruction; packing not bit-exact',
          '726bf332014cfe9a': 'Native fragment-coordinate special input',
          '6f991032523e15ed': 'Existing hand-reconstructed floor shader'}
def sha(b):return hashlib.sha256(b).hexdigest()
def inside(root, relative):
    p = (root / relative).resolve()
    if not p.is_relative_to(root.resolve()):raise ValueError('Path escapes input root')
    return p

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ['rootfs','emulator','vertex-map','fragment-map','output']:
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--tables',type=Path,action='append',required=True)
    a=p.parse_args()
    if sha((a.rootfs/'opt/hmi/ID5/bin/HmiMain3D').read_bytes()) != HMI_SHA256:
        raise ValueError('Unqualified head-unit input identity')
    if a.output.exists():raise FileExistsError('Refusing to overwrite evidence')
    a.output.resolve().relative_to(a.emulator.resolve())
    spec=importlib.util.spec_from_file_location('native_parser',a.emulator/'tools/inspect-sgx-shader.py')
    parser=importlib.util.module_from_spec(spec);spec.loader.exec_module(parser)
    a.output.mkdir(parents=True);report=[]
    for stage,mp in [('vertex',a.vertex_map),('fragment',a.fragment_map)]:
        m=json.loads(mp.read_text())
        for row in m['mappings']:
            h=row['shader_sha256'];short=h[:16]
            original=inside(a.rootfs/'opt/hmi/ID5/data/ro',row['asset_path']).read_bytes()
            if sha(original)!=h:raise ValueError('Shader input hash mismatch')
            source=inside(a.emulator,row['source_path']).read_bytes()
            if sha(source)!=row['source_essl_sha256']:raise ValueError('Host translation hash mismatch')
            native=parser.parse_shader(inside(a.rootfs/'opt/hmi/ID5/data/ro',row['asset_path']))
            symbols=[]
            for x in native['symbols']:
                b=bytes.fromhex(x['metadata_hex'])
                symbols.append(dict(name=x['name'],type=b[2],cls=b[3],base=b[12],count=b[13]))
            s=source.decode();entry=dict(stage=stage,asset=row['asset_path'],native_sha256=h,source_sha256=sha(source))
            try:
                if stage=='vertex':
                    offset=4
                    for sym in sorted((x for x in symbols if x['cls']==5 and x['name']!='gl_Position' and x['count']),key=lambda x:x['base']):
                        width=sym['type']-1
                        if width not in (1,2,3,4):raise ValueError('Unsupported output width')
                        values=[register('_output',offset+i) for i in range(width)]
                        value=values[0] if width==1 else f'vec{width}('+', '.join(values)+')'
                        s,n=re.subn(r'(?m)^\s*'+re.escape(sym['name'])+r' = [^;]+;',f'    {sym["name"]} = {value};',s)
                        if n!=1:raise ValueError('Ambiguous vertex output assignment')
                        offset+=width
                else:
                    if short in RETAIN:raise ValueError(RETAIN[short])
                    dirs=[d/short for d in a.tables if (d/short/'fragment.table_44.bin').exists()]
                    if len(dirs)!=1:raise ValueError('Missing or ambiguous native finalizer tables')
                    t44=(dirs[0]/'fragment.table_44.bin').read_bytes();t54=(dirs[0]/'fragment.table_54.bin').read_bytes()
                    if len(t44)%28 or len(t54)%20:raise ValueError('Partial native table record')
                    constants=bytes.fromhex(native['constant_data_hex'])
                    if len(constants)!=native['constant_count']*4:raise ValueError('Invalid constant length')
                    sources={i:f'uintBitsToFloat(0x{int.from_bytes(constants[i*4:i*4+4],"big"):08x}u)' for i in range(native['constant_count'])}
                    from packing import scalar
                    for sym in symbols:
                        if sym['cls']==3 and sym['type']!=24:
                            for i in range(sym['type']-1):sources[sym['base']+i]=scalar(sym,i)
                    lines=primary_assignments(symbols,list(struct.iter_unpack('<7I',t44)))+secondary_assignments(sources,list(struct.iter_unpack('<5I',t54)))
                    s=replace_main_initialization(s,lines)
                    entry.update(table44_sha256=sha(t44),table54_sha256=sha(t54),assignments=lines)
                out=a.output/(stage+'-'+short+'.glsl');out.write_text(s)
                row.update(source_path=out.resolve().relative_to(a.emulator.resolve()).as_posix(),source_essl_sha256=sha(s.encode()),basis='Native packed interface adapter; unchanged translated arithmetic. Emulator compatibility, not SGX bit-exact qualification.')
                entry.update(status='adapted',output_sha256=sha(s.encode()))
            except (ValueError,KeyError) as ex:
                entry.update(status='retained',reason=str(ex))
            report.append(entry)
        (a.output/(stage+'-map.json')).write_text(json.dumps(m,indent=2)+'\n')
    (a.output/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({status:sum(x['status']==status for x in report) for status in ['adapted','retained']}))
if __name__=='__main__':main()
