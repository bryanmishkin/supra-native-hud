"""Record original HU instructions for the Map DXS logical endpoint; no execution/network."""
import argparse
import hashlib
import json
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM
from elftools.elf.elffile import ELFFile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--image', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
data = args.image.read_bytes()
expected = 'cf4b7685a563b69b0626ab75493e3adf3782b29be75d161e7def801ed4d7c1b6'
assert hashlib.sha256(data).hexdigest() == expected, 'Wrong HU input image'
regions = {
    'navigation_constructor_fblock': (0x461d74, 0x461d94),
    'base_constructor_initial_state': (0x313360, 0x313380),
    'function_registration': (0x45c7b8, 0x45c7cc),
    'message_runtime_binding': (0x308904, 0x308928),
    'message_header_fields': (0x3089b0, 0x308a08),
    'request_operation': (0x44e748, 0x44e760),
    'navigation_proxy_acquisition': (0x27c328, 0x27c368),
}
result = {'image_sha256': expected, 'scope': 'Static disassembly only; dynamic endpoint unresolved.', 'regions': {}}
with args.image.open('rb') as f:
    elf = ELFFile(f)
    segments = [s for s in elf.iter_segments() if s['p_type'] == 'PT_LOAD']
    for label, (start, end) in regions.items():
        segment = next(s for s in segments if s['p_vaddr'] <= start and end <= s['p_vaddr'] + s['p_filesz'])
        code = segment.data()[start-segment['p_vaddr']:end-segment['p_vaddr']]
        result['regions'][label] = [{'address': hex(i.address), 'mnemonic': i.mnemonic, 'operands': i.op_str} for i in Cs(CS_ARCH_ARM, CS_MODE_ARM).disasm(code, start)]
args.output.write_text(json.dumps(result, indent=2) + '\n')
print('Recorded original instructions for seven bounded regions; no endpoint inferred.')
