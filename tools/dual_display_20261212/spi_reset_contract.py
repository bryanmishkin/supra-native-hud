"""Optional slave-SPI soft-reset model, matching retained QEMU imx_spi.c.

No receiver instructions, native returns or application state are changed.
This models register reset/disabled writes only; it does not assert that this
defect caused the observed receiver failure or model disabled-pin electrical IO.
"""


def transform(source):
    entry = '    struct Spi *p = o; MiniDig *s = p->s;\n    if (a == 0x18)'
    assert source.count(entry) == 1
    source = source.replace(entry, '''    struct Spi *p = o; MiniDig *s = p->s;
    /* Like hw/ssi/imx_spi.c, a disabled controller accepts only CONREG. */
    if (!(p->r[2] & 1) && a != 0x08) return;
    if (a == 0x18)''')
    old = '        p->r[2] &= ~4u; if (!(v & 1)) { p->ntx = p->nrx = 0; }'
    assert source.count(old) == 1
    source = source.replace(old, '''        p->r[2] &= ~4u;
        if (!(v & 1)) {
            /* CONREG survives soft reset; other registers and FIFO state do
             * not. spi_stat derives the empty-FIFO status bits (0x03). */
            uint32_t control = p->r[2];
            memset(p->r, 0, sizeof p->r); p->r[2] = control;
            p->ntx = p->nrx = 0; spi_irq(p); return;
        }''')
    return source


def gate_disabled_exchange(source):
    entry = 'static void spi_exchange(struct Spi *p, const uint8_t *in, uint8_t *out, int n)\n{\n'
    assert source.count(entry) == 1
    return source.replace(entry, entry+'''    if (!(p->r[2] & 1)) {
        /* A disabled controller does not receive or signal completion. Keep
         * the existing empty-FIFO transport bytes; this does not assert a
         * physical pull-up/down value on an undriven MISO wire. */
        memset(out,0,(n+3)&~3); return;
    }
''')
