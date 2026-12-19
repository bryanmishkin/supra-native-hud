"""Keep request GPIO delivery independent of the response-ready wait.

The prior GP transport held every incoming record after SPI, including request
wire transitions. That can prevent native code seeing the next request while
waiting for its readiness response. Only SPI transactions use that wait. Real
GPIO order, minimum pulse width, ready events and native timeouts are preserved.
"""
def transform(source):
    old='if (link_gap && link_waitrdy && qemu_clock_get_ns(QEMU_CLOCK_VIRTUAL) - link_x_ns < 5000000)'
    assert source.count(old)==1
    return source.replace(old,"if (line[0] == 'x' && link_gap && link_waitrdy && qemu_clock_get_ns(QEMU_CLOCK_VIRTUAL) - link_x_ns < 5000000)")
