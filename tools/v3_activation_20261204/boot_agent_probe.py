"""One bounded legacy-protocol inquiry to an isolated QEMU Ethernet endpoint.

This sends only ``help\n`` to the original agent's configured UDP port. The
native classifier recognizes printable legacy queries and replies with protocol
requirements. It does not attach a client, transfer an executable, or request
memory access. There is no physical-network interface or destination option.
"""
import hashlib
import json
import socket
import struct
import threading
import time


def checksum(data):
    if len(data) % 2:
        data += b'\0'
    value = sum(struct.unpack('!%dH' % (len(data)//2), data))
    while value >> 16:
        value = (value & 0xffff) + (value >> 16)
    return (~value) & 0xffff


def udp_frame(dst_mac, dst_ip, src_ip=None):
    payload = b'help\n'
    src_ip = src_ip or socket.inet_aton('169.254.1.1')
    udp = struct.pack('!4H', 40000, 2220, 8+len(payload), 0) + payload
    ip = struct.pack('!BBHHHBBH4s4s', 0x45, 0, 20+len(udp), 1, 0,
                     64, 17, 0, src_ip, dst_ip)
    ip = ip[:10] + struct.pack('!H', checksum(ip)) + ip[12:]
    return (dst_mac + bytes.fromhex('0200000000010800') + ip + udp).ljust(60, b'\0')


def udp_fields(frame):
    if len(frame) < 42 or frame[12:14] != b'\x08\x00' or frame[14] != 0x45:
        return None
    total = int.from_bytes(frame[16:18], 'big')
    if total < 28 or len(frame) < 14+total or frame[23] != 17:
        return None
    if int.from_bytes(frame[20:22], 'big') & 0x3fff:
        return None
    src, dst, size, _ = struct.unpack('!4H', frame[34:42])
    if size < 8 or size != total-20:
        return None
    return src, dst, frame[26:30], frame[30:34], frame[42:34+size]


def dhcp_reply(frame):
    """Disclosed address-assignment fixture, never a loader command.

    Accept only a complete Ethernet DHCP discover/request from this isolated
    peer. Offer the documentation address 192.0.2.2; no real network is routed.
    """
    fields = udp_fields(frame)
    if not fields or fields[:2] != (68, 67):
        return None
    request = fields[4]
    if len(request) < 240 or request[:3] != b'\x01\x01\x06' or request[236:240] != bytes.fromhex('63825363'):
        return None
    if request[28:34] != frame[6:12]:
        return None
    options, pos, ended = {}, 240, False
    while pos < len(request):
        kind = request[pos]; pos += 1
        if kind == 255:
            ended = True
            break
        if kind == 0:
            continue
        if pos == len(request):
            return None
        size = request[pos]; pos += 1
        if pos+size > len(request) or kind in options:
            return None
        options[kind] = request[pos:pos+size]; pos += size
    if not ended or options.get(53) not in (b'\x01', b'\x03'):
        return None
    server, address = socket.inet_aton('192.0.2.1'), socket.inet_aton('192.0.2.2')
    if options.get(54, server) != server or options.get(50, address) != address:
        return None
    reply = bytearray(240)
    reply[:3] = b'\x02\x01\x06'
    reply[4:8] = request[4:8]
    reply[10:12] = request[10:12]
    reply[16:20], reply[20:24] = address, server
    reply[28:44], reply[236:240] = request[28:44], request[236:240]
    response_type = 2 if options[53] == b'\x01' else 5
    reply.extend(bytes((53, 1, response_type, 54, 4))+server)
    reply.extend(bytes((51, 4))+struct.pack('!I', 300))
    reply.extend(bytes((1, 4))+socket.inet_aton('255.255.255.0'))
    reply.extend(bytes((3, 4))+server+bytes((255,)))
    reply.extend(bytes(max(0, 300-len(reply))))
    udp = struct.pack('!4H', 67, 68, 8+len(reply), 0)+reply
    ip = struct.pack('!BBHHHBBH4s4s', 0x45, 0, 20+len(udp), 2, 0, 64, 17, 0, server, b'\xff'*4)
    ip = ip[:10]+struct.pack('!H', checksum(ip))+ip[12:]
    return b'\xff'*6+bytes.fromhex('0200000000010800')+ip+udp


class Inquiry:
    def __init__(self, peer_port, qemu_port, out, dhcp_model=False):
        assert peer_port != qemu_port
        self.out = out
        self.destination = ('127.0.0.1', qemu_port)
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind(('127.0.0.1', peer_port))
        self.sock.settimeout(.1)
        self.stop = threading.Event()
        self.done = threading.Event()
        self.events = []
        self.error = None
        self.reply = None
        self.dhcp_model = dhcp_model
        self.host_ip = socket.inet_aton('192.0.2.1' if dhcp_model else '169.254.1.1')
        self.started = time.monotonic()
        self.thread = threading.Thread(target=self.run, daemon=True)

    def start(self):
        self.thread.start()

    def record(self, direction, frame):
        name = '%04d-%s.bin' % (len(self.events), direction)
        with (self.out/name).open('xb') as f:
            f.write(frame)
        self.events.append({'elapsed': time.monotonic()-self.started,
                            'direction': direction, 'file': name,
                            'bytes': len(frame),
                            'sha256': hashlib.sha256(frame).hexdigest()})

    def run(self):
        target, sent, last, target_since, leases = None, 0, 0, None, 0
        try:
            while not self.stop.is_set() and time.monotonic()-self.started < 40:
                try:
                    frame, peer = self.sock.recvfrom(65536)
                    assert peer == self.destination, 'Unexpected local emulator sender'
                    self.record('receiver-to-host', frame)
                    if self.dhcp_model and leases < 10:
                        response = dhcp_reply(frame)
                        if response:
                            self.record('modeled-dhcp-reply', response)
                            assert self.sock.sendto(response, self.destination) == len(response)
                            leases += 1
                    if (len(frame) >= 42 and frame[12:22] == bytes.fromhex('08060001080006040001')
                            and frame[28:32] != bytes(4)):
                        # A native ARP announcement supplies the configured IP;
                        # a DHCP request's 0.0.0.0 is not a configured address.
                        target = frame[22:28], frame[28:32]
                        if target_since is None:
                            target_since = time.monotonic()
                        if frame[38:42] == self.host_ip:
                            host_mac = bytes.fromhex('020000000001')
                            arp = (frame[22:28] + host_mac + bytes.fromhex('08060001080006040002')
                                   + host_mac + frame[38:42] + frame[22:32]).ljust(60, b'\0')
                            self.record('host-arp-reply', arp)
                            assert self.sock.sendto(arp, self.destination) == len(arp)
                    if (len(frame) >= 70 and frame[12:15] == bytes.fromhex('080045')
                            and frame[23] == 1 and frame[34:36] == b'\x03\x03'
                            and frame[62:66] == struct.pack('!HH', 40000, 2220)):
                        self.reply = {'kind': 'icmp-port-unreachable', 'frame_hex': frame.hex()}
                        self.done.set()
                        break
                    fields = udp_fields(frame)
                    if fields:
                        src, dst, src_ip, dst_ip, payload = fields
                        if src == 2220 and dst == 40000:
                            self.reply = {'kind': 'native-agent-udp', 'payload_hex': payload.hex(),
                                          'text': payload.decode('ascii', errors='replace'),
                                          'source_ip': socket.inet_ntoa(src_ip),
                                          'destination_ip': socket.inet_ntoa(dst_ip)}
                            self.done.set()
                            break
                except socket.timeout:
                    pass
                now = time.monotonic()
                if target and sent < 5 and now-last >= 1 and now-target_since >= (1 if self.dhcp_model else 0):
                    frame = udp_frame(*target, src_ip=self.host_ip)
                    self.record('host-to-receiver', frame)
                    assert self.sock.sendto(frame, self.destination) == len(frame)
                    last, sent = now, sent+1
        except BaseException as e:
            self.error = repr(e)
        finally:
            self.done.set()

    def finish(self):
        self.stop.set()
        if self.thread.ident is not None:
            self.thread.join(timeout=2)
        assert not self.thread.is_alive()
        self.sock.close()
        result = {'scope': __doc__, 'events': self.events, 'error': self.error,
                  'reply': self.reply, 'application_loading_tested': False,
                  'dhcp_model': self.dhcp_model,
                  'v3_activation_demonstrated': False}
        with (self.out/'inquiry.json').open('x') as f:
            json.dump(result, f, indent=2)
            f.write('\n')
        return result
