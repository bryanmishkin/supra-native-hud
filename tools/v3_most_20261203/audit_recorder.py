"""Static recorder ABI and versioned-import comparison; never executes input.

Complements audit_target.py. Captured library compatibility is not proof of
loader startup, capture privileges, interface visibility or vehicle execution.
"""
import argparse
import json
from pathlib import Path
import sys

from elftools.elf.elffile import ELFFile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from audit_target import inspect


def details(path):
    row=inspect(path)
    with path.open('rb') as f:
        elf=ELFFile(f);need={};definitions={}
        dynamic=next(s for s in elf.iter_segments() if s['p_type']=='PT_DYNAMIC')
        version_tags={t.entry.d_tag for t in dynamic.iter_tags()} & {'DT_VERSYM','DT_VERNEED','DT_VERDEF'}
        section=elf.get_section_by_name('.gnu.version_r')
        if section:
            for record,aux in section.iter_versions():
                for item in aux:
                    need[item.entry['vna_other'] & 0x7fff]=dict(library=record.name,version=item.name)
        section=elf.get_section_by_name('.gnu.version_d')
        if section:
            for record,aux in section.iter_versions():
                definitions[record.entry['vd_ndx']]=next(aux).name
        versions=elf.get_section_by_name('.gnu.version')
        symbols=elf.get_section_by_name('.dynsym') or dynamic
        unavailable_versions=[tag for tag,section_name in [('DT_VERSYM','.gnu.version'),('DT_VERNEED','.gnu.version_r'),('DT_VERDEF','.gnu.version_d')]
                              if tag in version_tags and elf.get_section_by_name(section_name) is None]
        imports=[];exports=[]
        for i,symbol in enumerate(symbols.iter_symbols()):
            if not symbol.name:continue
            ndx=versions.get_symbol(i).entry['ndx'] if versions else None
            hidden=isinstance(ndx,int) and bool(ndx & 0x8000)
            index=(ndx & 0x7fff) if isinstance(ndx,int) else None
            if symbol['st_shndx']=='SHN_UNDEF':
                imports.append(dict(name=symbol.name,weak=symbol['st_info']['bind']=='STB_WEAK',
                                    requirement=need.get(index)))
            elif symbol['st_info']['bind'] in ('STB_GLOBAL','STB_WEAK') and symbol['st_other']['visibility'] in ('STV_DEFAULT','STV_PROTECTED'):
                exports.append(dict(name=symbol.name,version=definitions.get(index) if index and index>1 else None,hidden=hidden))
        attrs=elf.get_section_by_name('.ARM.attributes')
        row.update(bytes=path.stat().st_size,elf_flags=hex(elf['e_flags']),osabi=elf['e_ident']['EI_OSABI'],
                   abi_version=elf['e_ident']['EI_ABIVERSION'],arm_attributes_hex=attrs.data().hex() if attrs else None,
                   unavailable_version_tables=unavailable_versions,
                   version_requirements=list(need.values()),version_definitions=definitions,
                   versioned_imports=imports,versioned_exports=exports)
    return row


def run(binary,runtime,baseline):
    candidate=details(binary);catalog={}
    for path in sorted(runtime.glob('*.so*')):
        row=inspect(path)
        if row['soname'] in catalog:
            assert catalog[row['soname']]['sha256']==row['sha256'],'Conflicting retained SONAME'
        catalog[row['soname']]=row
    pending=list(candidate['needed']);libraries=[];seen=set();missing=[]
    while pending:
        name=pending.pop()
        if name in seen:continue
        seen.add(name)
        if name not in catalog:missing.append(name);continue
        row=details(Path(catalog[name]['file']));libraries.append(row);pending.extend(row['needed'])
    loaded=[candidate]+libraries;resolution=[]
    for owner in loaded:
        for symbol in owner['versioned_imports']:
            req=symbol['requirement'];matches=[]
            for provider in loaded:
                if req and provider['soname']!=req['library']:continue
                for export in provider['versioned_exports']:
                    if export['name']!=symbol['name']:continue
                    if req and export['version']!=req['version']:continue
                    if not req and export['hidden']:continue
                    matches.append(dict(provider=provider['soname'],version=export['version']))
            resolution.append(dict(owner=owner['soname'],**symbol,matches=matches))
    strong_missing=[r for r in resolution if not r['weak'] and not r['matches']]
    weak_missing=[r for r in resolution if r['weak'] and not r['matches']]
    old=details(baseline)
    abi_fields=('bits','machine','little_endian','type','interpreter','elf_flags','osabi','abi_version','arm_attributes_hex')
    abi_comparison={k:dict(candidate=candidate[k],baseline=old[k],equal=candidate[k]==old[k]) for k in abi_fields}
    library_abi_checks=[dict(library=r['soname'],matches=all(r[k]==candidate[k] for k in
                        ('bits','machine','little_endian','elf_flags','osabi','abi_version'))) for r in libraries]
    return dict(candidate=candidate,libraries=libraries,missing_libraries=missing,
                import_resolution=resolution,unresolved_strong=strong_missing,unresolved_weak=weak_missing,
                baseline=dict(file=str(baseline),sha256=old['sha256']),abi_comparison=abi_comparison,
                library_abi_checks=library_abi_checks,
                source_scope='Retained target libraries and prior passive-recorder binary; no fresh vehicle identity match.',
                static_checks_passed=not missing and not strong_missing and not any(r['unavailable_version_tables'] for r in loaded) and all(v['equal'] for v in abi_comparison.values()) and all(r['matches'] for r in library_abi_checks),
                limits=['No target execution or live interface opened.','Symbol/ABI comparison does not establish runtime behavior.',
                        'Current target loader path, library identity, capture privileges and filesystem capacity remain runtime requirements.'])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('binary',type=Path);p.add_argument('--runtime',type=Path,required=True)
    p.add_argument('--baseline',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    # Reserve output before work so an existing report is never overwritten.
    with a.out.open('x') as output:
        result=run(a.binary,a.runtime,a.baseline)
        output.write(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(static_checks_passed=result['static_checks_passed'],
                         candidate_imports=len(result['candidate']['imports']),
                         all_imports=len(result['import_resolution']),
                         unresolved_strong=len(result['unresolved_strong']),
                         unresolved_weak=len(result['unresolved_weak']),
                         needed=result['candidate']['needed'],sha256=result['candidate']['sha256'])))
    return 0 if result['static_checks_passed'] else 1


if __name__=='__main__':raise SystemExit(main())
