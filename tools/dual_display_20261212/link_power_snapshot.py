"""Initialize the GP input from its level at power-on, not historical edges.

Before the GP process exists, GPIO history cannot generate interrupts in it.
Clocked SPI records in that prefix receive the existing disabled-controller
response, with no RX/FIFO/IRQ delivery. No protocol ACK is synthesized.
"""

def transform(source):
    marker='static void link_step(void *o)\n{'
    assert source.count(marker)==1
    helper=r'''
static void link_power_snapshot(MiniDig *s)
{
    char line[4200]; int level=0, have_level=0; unsigned gpio=0, spi=0;
    long boundary;
    /* Snapshot a finite prefix before either CPU or input timer runs. A record
     * appended concurrently after this boundary remains live input. */
    if (fseek(s->link_in,0,SEEK_END) || (boundary=ftell(s->link_in))<0 ||
        boundary>16*1024*1024 || fseek(s->link_in,0,SEEK_SET)) abort();
    while (ftell(s->link_in)<boundary && fgets(line,sizeof(line),s->link_in)) {
        long end=ftell(s->link_in);
        if (end>boundary || !strchr(line,'\n')) break;
        if (line[0]=='g') {
            int n; char extra;
            if (sscanf(line,"g %d %c",&n,&extra)!=1 || (n!=0 && n!=1)) abort();
            level=n; have_level=1; gpio++;
        } else if(line[0]=='x') {
            uint8_t in[2048],out[2048]; int n=0; unsigned b; const char *q=line+1;
            while (*q && *q!='\n') {
                q+=strspn(q," "); if(*q=='\n'||!*q)break;
                if(n==2048 || sscanf(q,"%2x",&b)!=1)abort();
                in[n++]=b;q+=2;
            }
            if(!n)abort();
            struct Spi *p=&s->spi[getenv("MINIDIG_LINKSPI")?atoi(getenv("MINIDIG_LINKSPI"))-1:1];
            if(p->r[2]&1)abort(); /* This helper is reset-time only. */
            spi_exchange(p,in,out,n);
            fprintf(s->link_out,"%" PRId64 " x",qemu_clock_get_ms(QEMU_CLOCK_VIRTUAL));
            for(int i=0;i<((n+3)&~3);i++)fprintf(s->link_out," %02x",out[i]);
            fprintf(s->link_out,"\n");spi++;
        } else if(line[0]!='w') abort();
        s->link_pos=end;
    }
    if(have_level)qemu_set_irq(s->req,level);
    fflush(s->link_out);
    fprintf(stderr,"link-power-snapshot: boundary=%ld consumed=%ld gpio=%u level=%d spi_disabled=%u\n",
        boundary,s->link_pos,gpio,have_level?level:-1,spi);
}
'''
    source=source.replace(marker,helper+'\n'+marker)
    start='        s->link = timer_new_ms(QEMU_CLOCK_VIRTUAL, link_step, s); timer_mod(s->link, 1);'
    assert source.count(start)==1
    return source.replace(start,'        link_power_snapshot(s);\n'+start)
