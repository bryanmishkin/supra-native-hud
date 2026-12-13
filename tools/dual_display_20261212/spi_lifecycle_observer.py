"""Observe actual slave-SPI boundary anomalies; never alter modeled state."""


def transform(source):
    point = 'static uint32_t spi_stat(struct Spi *p)'
    assert source.count(point) == 1
    helper = r'''
static void spi_observe_lifecycle(struct Spi *p, const char *kind, uint32_t a, uint32_t v, int n)
{
    const char *path=getenv("SUPRA_SPI_LIFECYCLE_LOG");
    static FILE *f; static unsigned count;
    if (!path) return;
    if (!f) { f=fopen(path,"wx"); if(!f) abort(); setvbuf(f,NULL,_IOLBF,0); }
    if (++count>10000) { if(count==10001) fprintf(f,"{\"truncated\":true}\n"); return; }
    struct timespec ht; clock_gettime(CLOCK_MONOTONIC,&ht);
    fprintf(f,"{\"kind\":\"%s\",\"host_ns\":%lld,\"gp_ns\":%lld,\"unit\":%d,\"address\":%u,\"value\":%u,\"bytes\":%d,\"control\":%u,\"interrupt_mask\":%u,\"status\":%u,\"tx_words\":%d,\"rx_words\":%d}\n",kind,(long long)ht.tv_sec*1000000000+ht.tv_nsec,(long long)qemu_clock_get_ns(QEMU_CLOCK_VIRTUAL),p->n,a,v,n,p->r[2],p->r[4],p->r[6],p->ntx,p->nrx);
}
'''
    source = source.replace(point, helper+point)
    entry = '    struct Spi *p = o; MiniDig *s = p->s;\n'
    assert source.count(entry) == 1
    source = source.replace(entry, entry+'''    if (a==8 && !(v&1)) spi_observe_lifecycle(p,"disable",a,v,0);
    if (a!=8 && !(p->r[2]&1)) spi_observe_lifecycle(p,"disabled-write",a,v,0);
''')
    entry = 'static void spi_exchange(struct Spi *p, const uint8_t *in, uint8_t *out, int n)\n{\n'
    assert source.count(entry) == 1
    source = source.replace(entry, entry+'''    if (!(p->r[2]&1) || p->ntx<(n+3)/4 || p->nrx>60 || (((p->r[2]>>20)&0xfff)+1)!=n*8)
        spi_observe_lifecycle(p,"exchange-anomaly",0,0,n);
''')
    return source
