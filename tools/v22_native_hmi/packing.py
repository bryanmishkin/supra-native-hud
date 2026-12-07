"""Native shader ABI adapters for the isolated retained head-unit emulator.

These functions change host interface packing, never the translated shader body.
Caller must verify the original shader and native finalizer table identities.
F32 and F16 are supported. Unknown encodings fail instead of being guessed.
"""
import re


def register(bank, index):
    if not 0 <= index < 128:
        raise ValueError('Register bank overflow')
    return f'{bank}[{index // 4}].' + 'xyzw'[index % 4]


def scalar(symbol, index):
    width = symbol['type'] - 1
    if width not in (1, 2, 3, 4) or not 0 <= index < width:
        raise ValueError('Unsupported scalar interface')
    return symbol['name'] if width == 1 else symbol['name'] + '.' + 'xyzw'[index]


def unique(items, description):
    items = list(items)
    if len(items) != 1:
        raise ValueError(f'{description}: expected one match, found {len(items)}')
    return items[0]


def primary_assignments(symbols, rows):
    """table_44 rows are ordered physical words, not PA vec4 indices."""
    result = []
    offset = 0
    for kind, _, logical, selector, encoding, _, words in rows:
        varying = unique((s for s in symbols if s['cls'] == 6 and
                          s['base'] // 4 == logical), 'Varying')
        if kind == 0:
            values = [scalar(varying, i) for i in range(varying['type'] - 1)]
        elif kind == 1:
            if varying['type'] != 3:
                raise ValueError('Expected vec2 texture coordinates')
            sampler = unique((s for s in symbols if s['type'] == 24 and
                              s['base'] == selector >> 16), 'Sampler')
            value = f'texture({sampler["name"]}, {varying["name"]})'
            values = [value + '.' + c for c in 'xyzw']
        else:
            raise ValueError('Unsupported native input row kind')
        if encoding == 1:
            if len(values) % 2:
                values.append('0.0')
            values = ['uintBitsToFloat(packHalf2x16(vec2(' +
                      ', '.join(values[i:i + 2]) + ')))'
                      for i in range(0, len(values), 2)]
        elif encoding != 0:
            raise ValueError('Unsupported native input encoding')
        if len(values) != words:
            raise ValueError('Native physical word count disagrees with interface')
        result.extend(f'    {register("pa", offset + i)} = {v};'
                      for i, v in enumerate(values))
        offset += words
    return result


def secondary_assignments(sources, rows):
    """table_54 destination high16 gives the F16 bit offset."""
    copies = {}
    occupied = set()
    for source, source_bit, destination, _, encoding in rows:
        if source == 0xffffffff:
            if encoding != 4:
                raise ValueError('Unqualified special constant')
            continue  # Native special/literal row, not a source-uniform copy.
        if source_bit or source not in sources:
            raise ValueError('Missing or unsupported constant source')
        word, bit = destination & 0xffff, destination >> 16
        register('sa', word)
        if encoding == 1 and bit in (0, 16):
            key = (word, bit)
            if key in occupied or (word, 'f32') in occupied:
                raise ValueError('Overlapping constant copy')
            occupied.add(key)
            pair = copies.setdefault(word, ['0.0', '0.0'])
            pair[bit // 16] = sources[source]
        elif encoding == 0 and bit == 0:
            if any(k[0] == word for k in occupied):
                raise ValueError('Overlapping constant copy')
            occupied.add((word, 'f32'))
            copies[word] = sources[source]
        else:
            raise ValueError('Unsupported constant encoding or bit offset')
    result = []
    for word, value in copies.items():
        if isinstance(value, list):
            value = 'uintBitsToFloat(packHalf2x16(vec2(' + ', '.join(value) + ')))'
        result.append(f'    {register("sa", word)} = {value};')
    return result


def replace_main_initialization(source, assignments):
    pattern = r'(void main\(\)\s*\{).*?(    primary_program\(\);)'
    matches = list(re.finditer(pattern, source, re.S))
    if len(matches) != 1:
        raise ValueError('Expected one translated main/primary-program boundary')
    match = matches[0]
    # Preserve every instruction in the translated function bodies and output.
    return (source[:match.start()] + match[1] + '\n' + '\n'.join(assignments) +
            '\n' + match[2] + source[match.end():])
