#!/usr/bin/env python3
"""Static ELF audit against owner-captured QNX runtime; never executes a binary.
Uses GNU readelf, not ldd. Missing loader bytes or indirect dependency is explicit.
"""
import argparse, hashlib, json, re, subprocess
from pathlib import Path

def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def readelf(p,*flags):
    r=subprocess.run(['readelf',*flags,str(p)],capture_output=True,text=True,timeout=30)
    # Captured stripped QNX libc has PT_DYNAMIC but no .dynamic section header.
    # GNU readelf still parses its image hash/symbol table with -D.
    if r.returncode or (r.stderr.strip() and r.stderr.strip()!='readelf: Error: no .dynamic section in the dynamic segment'):
        raise ValueError(f'readelf failed for {p.name}: {r.stderr}')
    return r.stdout

def split_name(name):
    if '@@' in name:
        n,v=name.split('@@',1);return n,v,True
    if '@' in name:
        n,v=name.split('@',1);return n,v,False
    return name,None,True

def parse_symbols(output):
    imports=[];exports=[]
    for line in output.splitlines():
        # GNU readelf prints stripped QNX shared-library exports with an
        # unavailable section table as e.g. "bad section index[  8]".  The
        # previous single-token Ndx parser silently discarded those exports,
        # making libc imports appear unresolved even though the captured
        # runtime image's hash/symbol inventory contains them.
        m=re.match(r'\s*\d+:\s+[0-9a-fA-F]+\s+\d+\s+\S+\s+(GLOBAL|WEAK)\s+(DEFAULT|PROTECTED)\s+(UND|bad section index\[\s*\d+\s*\]|\S+)\s+(\S+)',line)
        if not m:continue
        bind,visibility,ndx,name=m.groups();n,ver,default=split_name(name)
        row=dict(name=n,version=ver,default=default,weak=bind=='WEAK')
        (imports if ndx=='UND' else exports).append(row)
    return imports,exports

def inspect(p):
    h=readelf(p,'-h');d=readelf(p,'-d'); l=readelf(p,'-l');v=readelf(p,'--version-info');s=readelf(p,'--dyn-syms','--wide')
    if '.dynsym' not in s:s=readelf(p,'-D','-s','--wide')
    version_provider={};provider=None;in_need=False
    for line in v.splitlines():
        if 'Version needs section' in line: in_need=True;continue
        if 'Version definition section' in line or 'Version symbols section' in line:in_need=False
        if not in_need:continue
        m=re.search(r'File: (\S+)',line)
        if m:provider=m.group(1)
        m=re.search(r'Name: (\S+)\s+Flags:',line)
        if m and provider:version_provider.setdefault(m.group(1),set()).add(provider)
    imports,exports=parse_symbols(s)
    needed=re.findall(r'\(NEEDED\).*?\[(.*?)\]',d)
    soname=re.search(r'\(SONAME\).*?\[(.*?)\]',d)
    interpreter=re.search(r'Requesting program interpreter: (.*?)\]',l)
    architecture='ARM' if re.search(r'Machine:\s+ARM\s*$',h,re.M) else 'other'
    return dict(name=p.name,sha256=digest(p),arm32_le=architecture=='ARM' and 'ELF32' in h and 'little endian' in h,eabi5='Version5 EABI' in h,elf_type=re.search(r'Type:\s+(\S+)',h).group(1),soname=soname.group(1) if soname else p.name,needed=needed,interpreter=interpreter.group(1) if interpreter else None,version_provider={k:sorted(x) for k,x in version_provider.items()},imports=imports,exports=exports)

def resolve_imports(image, libs):
    missing=[];resolved=[]
    for s in image['imports']:
        if s['weak']:continue
        required_providers=image['version_provider'].get(s['version'],[]) if s['version'] else []
        matches=[]
        for lib in libs:
            if required_providers and lib['soname'] not in required_providers:continue
            if any(x['name']==s['name'] and ((x['version']==s['version']) if s['version'] else (x['version'] is None or x['default'])) for x in lib['exports']):matches.append(lib['soname'])
        row={'name':s['name'],'version':s['version'],'required_providers':required_providers,'matching_providers':sorted(set(matches))}
        (resolved if matches else missing).append(row)
    return resolved,missing

def audit(binary,runtime,adapter=None):
    c=inspect(binary);libs={};excluded=[]
    for p in sorted(runtime.glob('*.so*')):
        if not p.is_file() or p.open('rb').read(4)!=b'\x7fELF':continue
        try:r=inspect(p)
        except Exception as e:excluded.append({'name':p.name,'error':str(e)});continue
        if not r['arm32_le'] or not r['eabi5']:excluded.append({'name':p.name,'error':'wrong architecture/ABI'});continue
        for key in {p.name,r['soname']}:
            if key in libs and libs[key]['sha256']!=r['sha256']:raise ValueError('ambiguous library '+key)
            libs[key]=r
    def closure(names):
        pending=list(names);seen=set();available={};missing=[]
        while pending:
            name=pending.pop()
            if name in seen:continue
            seen.add(name)
            if name not in libs:missing.append(name);continue
            r=libs[name];available[r['soname']]=r;pending.extend(r['needed'])
        return list(available.values()),sorted(set(missing))
    available,missing=closure(c['needed']);resolved,unresolved=resolve_imports(c,available+[c]);loader_name=Path(c['interpreter']).name if c['interpreter'] else ''
    loader_observed=bool(loader_name and (runtime/loader_name).is_file());loader_verified=False
    if loader_observed:
        loader=inspect(runtime/loader_name);loader_verified=loader['arm32_le'] and loader['eabi5']
    result={'candidate':{k:v for k,v in c.items() if k not in ('exports','imports')},'captured_library_hashes':{r['soname']:r['sha256'] for r in available},'missing_link_dependencies':missing,'resolved_strong_imports':resolved,'unresolved_strong_imports':unresolved,'architecture_and_expected_interpreter':c['arm32_le'] and c['eabi5'] and c['elf_type']=='EXEC' and c['interpreter']=='/usr/lib/ldqnx.so.2','loader_bytes_architecture_verified':loader_verified,'excluded_library_inventory':excluded,'candidate_dependency_and_symbol_gate':not missing and not unresolved,'actual_loader_runtime_proven':False,'production_or_vehicle_use_approved':False}
    if adapter:
        lib=libs.get('libsys_dsi_colibry.cpp-ne.so.8');required=sorted(set(re.findall(r'need\(lib_,\s*"([^"]+)"\)',adapter.read_text())))
        if not required:raise ValueError('DSI source missing dynamic symbol requirements')
        actual=lib['exports'] if lib else []
        matches=[n for n in required if any(x['name']==n and (x['version'] is None or x['default']) for x in actual)]
        ac,am=closure([lib['soname']]) if lib else ([],['libsys_dsi_colibry.cpp-ne.so.8'])
        result['dsi_dynamic_lookup']={'required':required,'matched':matches,'unresolved':sorted(set(required)-set(matches)),'missing_library_dependencies':am,'captured_sha256':lib['sha256'] if lib else None,'object_layout_or_runtime_abi_proven':False}
    result['static_checks_complete']=result['architecture_and_expected_interpreter'] and result['candidate_dependency_and_symbol_gate'] and loader_verified and (not adapter or (not result['dsi_dynamic_lookup']['unresolved'] and not result['dsi_dynamic_lookup']['missing_library_dependencies']))
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('binary',type=Path);p.add_argument('runtime',type=Path);p.add_argument('output',type=Path);p.add_argument('--adapter',type=Path);a=p.parse_args();r=audit(a.binary,a.runtime,a.adapter);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'candidate':r['candidate']['name'],'arch':r['architecture_and_expected_interpreter'],'resolved_imports':len(r['resolved_strong_imports']),'versioned_imports':sum(x['version'] is not None for x in r['resolved_strong_imports']),'missing_link_dependencies':r['missing_link_dependencies'],'unresolved_imports':r['unresolved_strong_imports'],'loader_bytes_verified':r['loader_bytes_architecture_verified'],'dsi':r.get('dsi_dynamic_lookup'),'complete':r['static_checks_complete']},indent=2));return 0 if r['static_checks_complete'] else 2
if __name__=='__main__':raise SystemExit(main())
