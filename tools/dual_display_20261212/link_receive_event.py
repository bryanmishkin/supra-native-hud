"""Make an actual external SPI receive raise the same event as local receives.

The retained model's local-device path sets rxnew when it puts bytes in RX,
but its paired-processor path omits it. With SPIDELAY enabled, spi_irq requires
rxnew even after the existing wire deadline. No reply or firmware state is made
up: this applies only while consuming an actual reply into the hardware FIFO.
"""


def transform(source):
    old = '                    if (p->nrx < 64) { p->rx[p->nrx++] = r; }'
    assert source.count(old) == 1
    return source.replace(old, '''                    if (p->nrx < 64) {
                        p->rx[p->nrx++] = r;
                        /* Match spi_run's local-device receive path. The
                         * existing rdy deadline and interrupt mask still apply. */
                        p->rxnew = 1;
                    }''')
