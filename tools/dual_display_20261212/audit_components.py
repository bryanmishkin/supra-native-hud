#!/usr/bin/env python3
"""Static component audit against retained libraries; no target execution."""
import argparse,hashlib,json
from pathlib import Path
from elftools.elf.elffile import ELFFile
p=argparse.ArgumentParser();p.add_argument('build',type=Path);p.add_argument('runtime',type=Path);p.add_argument('output',type=Path);p.add_argument('--extra-library',action='append',default=[]);p.add_argument('--artifact',action='append',default=[]);a=p.parse_args()
assert not a.output.exists()
def inspect(path):
 with path.open('rb') as f:
  e=ELFFile(f);d=next(s for s in e.iter_segments() if s['p_type']=='PT_DYNAMIC');tags=list(d.iter_tags());syms=list(d.iter_symbols())
  return dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),size=path.stat().st_size,architecture=e['e_machine'],bits=e.elfclass,little_endian=e.little_endian,eabi_version=e['e_flags']>>24,interpreter=next((s.get_interp_name() for s in e.iter_segments() if s['p_type']=='PT_INTERP'),None),needed=[t.needed for t in tags if t.entry.d_tag=='DT_NEEDED'],version_tags=[t.entry.d_tag for t in tags if t.entry.d_tag in ('DT_VERNEED','DT_VERDEF','DT_VERSYM')],imports=[s.name for s in syms if s.name and s['st_shndx']=='SHN_UNDEF' and s['st_info']['bind']=='STB_GLOBAL'],exports=[s.name for s in syms if s.name and s['st_shndx']!='SHN_UNDEF' and s['st_info']['bind'] in ('STB_GLOBAL','STB_WEAK')])
paths={}
for rel in ('lib','usr/lib','opt/sys/lib','boot/lib'):
 for f in (a.runtime/rel).glob('*.so*'):
  if f.is_file() and f.read_bytes()[:4]==b'\x7fELF':paths.setdefault(f.name,f)
for spec in a.extra_library:
 name,path=spec.split('=',1);path=Path(path);assert path.is_file()
 if name in paths:assert paths[name].read_bytes()==path.read_bytes()
 paths[name]=path
reports=[]
for name in (a.artifact or ['cluster-render-qnx','dual-panel-probe-qnx']):
 r=inspect(a.build/name);pending=list(r['needed']);libs={};missing=[]
 while pending:
  n=pending.pop()
  if n in libs or n in missing:continue
  if n not in paths:missing.append(n);continue
  lib=inspect(paths[n]);libs[n]=lib;pending.extend(lib['needed'])
 exports=set(r['exports'])
 for lib in libs.values():exports.update(lib['exports'])
 unresolved=sorted(set(r['imports'])-exports)
 r.pop('exports');r.update(filename=name,missing_libraries=missing,unresolved_import_names=unresolved,retained_libraries={n:{k:v for k,v in d.items() if k not in ('imports','exports')} for n,d in libs.items()},name_comparison_passed=not missing and not unresolved,version_resolution_proven=False,target_execution=False,scope='Name-level dynamic import comparison; GNU symbol version resolution not asserted. Retained rootfs identity, not a fresh installed match.')
 reports.append(r)
a.output.write_text(json.dumps(dict(artifacts=reports),indent=2)+'\n')
for r in reports:print(json.dumps({k:r[k] for k in ('filename','sha256','architecture','bits','eabi_version','interpreter','missing_libraries','unresolved_import_names','name_comparison_passed')}))
