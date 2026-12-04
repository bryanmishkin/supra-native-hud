"""Bounded loopback UDP endpoint for a separately installed development client.

Opaque datagrams are wrapped in Ethernet for one isolated QEMU socket backend.
This is not rtserv2, a loader, or a physical-network bridge. No protocol commands
are generated here. DHCP/ARP model only the existing private emulator network.
"""
import hashlib
import json
import selectors
import socket
import struct
import threading
import time

from boot_agent_probe import checksum, dhcp_reply, udp_fields

HOST_IP = socket.inet_aton('192.0.2.1')
TARGET_IP = socket.inet_aton('192.0.2.2')
HOST_MAC = bytes.fromhex('020000000001')
MAX_PAYLOAD = 1472


def packet(mac, payload, source_port, ident=0):
    if not 0 < len(payload) <= MAX_PAYLOAD:
        raise ValueError('Only unfragmented UDP payloads of 1..1472 bytes supported')
    udp = struct.pack('!4H', source_port, 2220, 8+len(payload), 0) + payload
    pseudo = HOST_IP + TARGET_IP + struct.pack('!BBH', 0, 17, len(udp))
    value = checksum(pseudo+udp) or 0xffff
    udp = udp[:6] + struct.pack('!H', value) + udp[8:]
    ip = struct.pack('!BBHHHBBH4s4s', 0x45, 0, 20+len(udp), ident & 0xffff,
                     0, 64, 17, 0, HOST_IP, TARGET_IP)
    ip = ip[:10] + struct.pack('!H', checksum(ip)) + ip[12:]
    return (mac + HOST_MAC + b'\x08\x00' + ip + udp).ljust(60, b'\0')


def checked_udp(frame):
    fields = udp_fields(frame)
    if fields is None or checksum(frame[14:34]) != 0:
        return None
    size = int.from_bytes(frame[38:40], 'big')
    udp = frame[34:34+size]
    # IPv4 permits an omitted UDP checksum; preserve that distinction in bytes.
    pseudo = fields[2] + fields[3] + struct.pack('!BBH', 0, 17, size)
    if udp[6:8] != b'\0\0' and checksum(pseudo+udp) != 0:
        return None
    return fields


class Relay:
    def __init__(self, peer_port, qemu_port, out, client_port=0, seconds=45,
                 record_limit=2000, byte_limit=4*1024*1024):
        if not 0 < seconds <= 60 or not 1 <= record_limit <= 10000 or not 1 <= byte_limit <= 16*1024*1024:
            raise ValueError('Relay requires bounded duration and evidence limits')
        self.out = out
        self.duration = seconds
        self.started = time.monotonic()
        self.destination = ('127.0.0.1', qemu_port)
        self.sockets = []
        try:
            self.eth = self.bind(peer_port)
            self.client = self.bind(client_port)
            self.endpoint = self.client.getsockname()
            if len({self.eth.getsockname()[1], self.endpoint[1], qemu_port}) != 3:
                raise ValueError('UDP endpoints must be distinct')
        except BaseException:
            for sock in self.sockets:
                sock.close()
            raise
        self.stop, self.done, self.ready = (threading.Event() for _ in range(3))
        self.events, self.error, self.remote, self.mac = [], None, None, None
        self.ready_at, self.leases = None, 0
        self.record_limit, self.byte_limit, self.bytes = record_limit, byte_limit, 0
        self.counts = {'client_to_receiver': 0, 'receiver_to_client': 0,
                       'rejected_client': 0, 'rejected_peer': 0,
                       'unsupported_or_bad_packet': 0, 'evidence_limit': 0}
        self.reason = None
        self.thread = threading.Thread(target=self.run, daemon=True)

    def bind(self, port):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sockets.append(sock)
        sock.bind(('127.0.0.1', port))
        sock.setblocking(False)
        return sock

    def start(self):
        self.thread.start()

    def record(self, direction, raw, **extra):
        if len(self.events) >= self.record_limit or self.bytes+len(raw) > self.byte_limit:
            self.counts['evidence_limit'] += 1
            self.reason = 'evidence-limit; forwarding stopped before unrecorded transmission'
            self.stop.set()
            return False
        name = '%04d-%s.bin' % (len(self.events), direction)
        with (self.out/name).open('xb') as f:
            if f.write(raw) != len(raw):
                raise OSError('Short evidence write')
        self.bytes += len(raw)
        self.events.append({'elapsed': time.monotonic()-self.started, 'direction': direction,
                            'file': name, 'bytes': len(raw),
                            'sha256': hashlib.sha256(raw).hexdigest(), **extra})
        return True

    def transmit(self, raw, direction):
        if self.record(direction, raw):
            if self.eth.sendto(raw, self.destination) != len(raw):
                raise OSError('Short emulator datagram write')
            return True
        return False

    def from_client(self, raw, addr):
        if not self.record('client-input', raw, peer=list(addr)):
            return
        if (addr[0] != '127.0.0.1' or not self.ready.is_set()
                or not 0 < len(raw) <= MAX_PAYLOAD
                or (self.remote is not None and addr != self.remote)):
            self.counts['rejected_client'] += 1
            return
        self.remote = addr
        if self.transmit(packet(self.mac, raw, addr[1], len(self.events)), 'relay-to-receiver'):
            self.counts['client_to_receiver'] += 1

    def from_receiver(self, raw, addr):
        if not self.record('receiver-input', raw, peer=list(addr)):
            return
        if addr != self.destination:
            self.counts['rejected_peer'] += 1
            return
        fields = checked_udp(raw)
        if fields and fields[:2] == (68, 67):
            response = dhcp_reply(raw)
            if response and self.leases < 10:
                if self.mac is not None and raw[6:12] != self.mac:
                    self.counts['rejected_peer'] += 1
                    return
                self.mac = raw[6:12]
                if self.transmit(response, 'modeled-dhcp-reply'):
                    self.leases += 1
            return
        if (self.mac and len(raw) >= 42 and raw[6:12] == self.mac
                and raw[12:22] == bytes.fromhex('08060001080006040001')
                and raw[22:28] == self.mac and raw[28:32] == TARGET_IP):
            if self.ready_at is None:
                self.ready_at = time.monotonic()+1
            if raw[38:42] == HOST_IP:
                arp = (self.mac+HOST_MAC+bytes.fromhex('08060001080006040002')
                       + HOST_MAC+HOST_IP+self.mac+TARGET_IP).ljust(60, b'\0')
                self.transmit(arp, 'modeled-arp-reply')
            return
        if (fields and self.remote and raw[:6] == HOST_MAC and raw[6:12] == self.mac
                and fields[:4] == (2220, self.remote[1], TARGET_IP, HOST_IP)
                and 0 < len(fields[4]) <= MAX_PAYLOAD):
            if self.record('client-output', fields[4], peer=list(self.remote)):
                if self.client.sendto(fields[4], self.remote) != len(fields[4]):
                    raise OSError('Short client datagram write')
                self.counts['receiver_to_client'] += 1
            return
        self.counts['unsupported_or_bad_packet'] += 1

    def run(self):
        try:
            with selectors.DefaultSelector() as selected:
                selected.register(self.eth, selectors.EVENT_READ, self.from_receiver)
                selected.register(self.client, selectors.EVENT_READ, self.from_client)
                while not self.stop.is_set():
                    now = time.monotonic()
                    if now-self.started >= self.duration:
                        self.reason = 'duration-limit'
                        break
                    if self.ready_at is not None and now >= self.ready_at and not self.ready.is_set():
                        with (self.out/'relay-ready.json').open('x') as f:
                            json.dump({'endpoint': self.endpoint, 'elapsed': now-self.started,
                                       'witness': 'native configured-address ARP after modeled DHCP; not client handshake'}, f)
                        self.ready.set()
                    for key, _ in selected.select(timeout=.05):
                        if self.stop.is_set():
                            break
                        raw, addr = key.fileobj.recvfrom(65536)
                        key.data(raw, addr)
        except BaseException as e:
            self.error = repr(e)
            self.reason = 'error'
        finally:
            for sock in self.sockets:
                sock.close()
            self.done.set()

    def finish(self):
        self.stop.set()
        if self.thread.ident is not None:
            self.thread.join(timeout=2)
        else:
            for sock in self.sockets:
                sock.close()
        if self.thread.is_alive():
            raise RuntimeError('Relay failed to stop')
        result = {'scope': __doc__, 'endpoint': self.endpoint, 'events': self.events,
                  'counts': self.counts, 'error': self.error, 'dhcp_responses': self.leases,
                  'stop_reason': self.reason or 'owner-finished', 'duration_limit': self.duration,
                  'elapsed_seconds': time.monotonic()-self.started, 'evidence_bytes': self.bytes,
                  'record_limit': self.record_limit, 'byte_limit': self.byte_limit,
                  'sockets_closed': all(s.fileno() == -1 for s in self.sockets),
                  'rtserv2_handshake_tested': False, 'application_loading_tested': False}
        with (self.out/'relay.json').open('x') as f:
            json.dump(result, f, indent=2)
            f.write('\n')
        return result


def inquiry_control(relay):
    """Two real host UDP requests, no installed rtserv2 client or load operation."""
    if not relay.ready.wait(timeout=25):
        raise TimeoutError('Emulator relay address readiness not observed')
    queries = []
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        client.bind(('127.0.0.1', 0))
        for payload in (b'help\n', b'help \n'):
            client.sendto(payload, relay.endpoint)
            query = {'request_hex': payload.hex(), 'sent_elapsed': time.monotonic()-relay.started,
                     'replies': []}
            # The native legacy agent can duplicate a reply. Drain the first
            # exchange before the next inquiry; the independent PCAP audit also
            # requires each distinct request and its ordered receiver traffic.
            client.settimeout(5)
            deadline = time.monotonic()+5
            while time.monotonic() < deadline:
                try:
                    raw, addr = client.recvfrom(65536)
                except socket.timeout:
                    break
                if addr != relay.endpoint or b'INDRT2 protocol required. Use rtserv2 to connect!' not in raw:
                    raise AssertionError('Native availability reply missing')
                query['replies'].append({'reply_hex': raw.hex(), 'source': list(addr),
                                         'elapsed': time.monotonic()-relay.started})
                client.settimeout(1)
            if not query['replies']:
                raise AssertionError('No response to inquiry')
            queries.append(query)
    return queries
