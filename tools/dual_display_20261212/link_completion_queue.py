"""Isolated peripheral control: a pending GPIO IRQ cannot block SPI replies.

Retains the existing edge-hold model, but separates its bounded FIFO from the
completion stream. This is a host device-model experiment, not a receiver fix
or a claim that physical GPIO hardware queues edges this way.
"""

def transform(source):
    point = 'static void link_poll(void *o);'
    assert source.count(point) == 1
    helper = r'''
/* A deferred ready interrupt must not stop reading physical SPI completions.
 * Bounded, lossless experiment queue; overflow fails the emulator explicitly. */
static struct { char line[256][512]; unsigned head, count; } link_deferred;
static void link_defer(const char *line)
{
    if (link_deferred.count == 256 || strlen(line) >= 512) {
        fprintf(stderr,"supra-link-queue: overflow; run invalid\n"); abort();
    }
    strcpy(link_deferred.line[(link_deferred.head+link_deferred.count)%256],line);
    link_deferred.count++;
}
static int link_dequeue(char *line)
{
    if (!link_deferred.count) return 0;
    strcpy(line,link_deferred.line[link_deferred.head]);
    link_deferred.head=(link_deferred.head+1)%256;link_deferred.count--;return 1;
}
'''
    source=source.replace(point,helper+point)
    old='''        while (fgets(line, sizeof line, s->link.in)) {
            long ms; char c; int n = 0; long before = s->link.pos;
            if (!strchr(line, '\\n')) { break; }
            s->link.pos = ftell(s->link.in);'''
    new='''        for (;;) {
            long ms; char c; int n = 0; long before = s->link.pos;
            unsigned ready_bit=getenv("MINIKSS_RDYBIT") ? atoi(getenv("MINIKSS_RDYBIT")) : 5;
            int pending=(reg32(s,0xB062000Cu)>>ready_bit)&1;
            int queued=!pending && link_dequeue(line);
            if (!queued) {
                if (!fgets(line,sizeof line,s->link.in)) break;
                if (!strchr(line,'\\n')) break;
                s->link.pos=ftell(s->link.in);
                int qp,qb,ql;long qt;
                if (sscanf(line,"%ld p %d.%d %d",&qt,&qp,&qb,&ql)==4 &&
                    qp*256+qb==s->link.rdy && link_deferred.count) {
                    link_defer(line);continue;
                }
            }'''
    assert source.count(old)==1
    source=source.replace(old,new)
    start=source.index('                        s->link.pos = before; break;   /* MINIKSS_LINKHOLD=1')
    end=source.index(' */',start)+3
    source=source[:start]+'''                        link_defer(line); continue; /* Preserve the edge, read later SPI replies. */'''+source[end:]
    return source
