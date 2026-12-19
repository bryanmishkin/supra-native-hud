"""Keep each queued GP request transition until its prior IRQ is acknowledged.

Matches the existing paired FP edge-hold experiment. This is an explicit host
scheduling accommodation, not a physical pulse-width or clock-rate claim.
"""
def transform(source):
    decl='    QEMUTimer *link; FILE *link_in, *link_out; long link_pos;'
    assert source.count(decl)==1
    source=source.replace(decl,decl+'\n    unsigned link_req_port, link_req_pin;')
    pin='        s->req = qdev_get_gpio_in(DEVICE(&s->soc.gpio[port - 1]), pin);'
    assert source.count(pin)==1
    source=source.replace(pin,pin+'\n        s->link_req_port=port-1; s->link_req_pin=pin;')
    marker='            s->link_pos = ftell(s->link_in);'
    assert source.count(marker)==1
    guard='''            /* Preserve the current wire level and next input record while
             * the native GPIO interrupt for that wire remains unacknowledged.
             * Never clear the IRQ or create a native event on the guest's behalf. */
            if (line[0]=='g') {
                IMXGPIOState *g=&s->soc.gpio[s->link_req_port];
                uint32_t bit=1u << s->link_req_pin;
                if (g->isr & g->imr & bit) { hold=1; break; }
            }
'''
    return source.replace(marker,guard+marker)
