"""Model the external-interrupt enable aliases used by retained native code.

The native driver writes bit masks to +04/+08 and reads enable state at +00.
Pending +0C and W1C +10 remain distinct. Edge polarity/filter modes are not
implemented by this narrow correction; the existing wire model is preserved.
"""


def transform(source):
    start = source.index('    if ((a & ~3u) == 0xB0620010u || (a & ~3u) == 0xB062000Cu)')
    end = source.index('    if ((a & ~3u) == 0xB0A12408u', start)
    block = '''    /* External IRQ aliases: +00 enable state, +04 set, +08 clear.
     * Native +10 clears pending; masking must not clear the pending flag. */
    if ((a & ~3u) == 0xB0620004u)
        stl_le_p(s->reg+0x620000,reg32(s,0xB0620000u)|((uint32_t)v << (8*(a&3))));
    if ((a & ~3u) == 0xB0620008u)
        stl_le_p(s->reg+0x620000,reg32(s,0xB0620000u)&~((uint32_t)v << (8*(a&3))));
    if ((a & ~3u) == 0xB0620010u || (a & ~3u) == 0xB062000Cu ||
        (a & ~3u) == 0xB0620004u || (a & ~3u) == 0xB0620008u) {
        if ((a & ~3u) == 0xB0620010u)
            stl_le_p(s->reg+0x62000C,reg32(s,0xB062000Cu)&~((uint32_t)v << (8*(a&3))));
        uint32_t active=reg32(s,0xB062000Cu)&reg32(s,0xB0620000u);
        for(int b=0;b<32;b++) irc_set(s,69+b,(active>>b)&1);
    }
'''
    source = source[:start] + block + source[end:]
    old = 'irc_set(s, 69 + rb, 1);'
    assert source.count(old) == 1
    source = source.replace(old, 'irc_set(s,69+rb,(reg32(s,0xB0620000u)>>rb)&1);')
    old = 'stl_le_p(s->reg + 0x62000C, reg32(s, 0xB062000Cu) | 1u << bit); irc_set(s, irq, 1);'
    assert source.count(old) == 1
    return source.replace(old, 'stl_le_p(s->reg + 0x62000C, reg32(s, 0xB062000Cu) | 1u << bit); irc_set(s,irq,(reg32(s,0xB0620000u)>>bit)&1);')
