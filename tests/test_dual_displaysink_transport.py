"""Reuse real TCP/UDP boundary controls for the separate continuous client."""
import pathlib,subprocess,tempfile,unittest,time,struct
from test_pip_transport import Transport as Original,discovery,acknowledgment,event,completion
ROOT=pathlib.Path(__file__).resolve().parents[1]
class Continuous(Original):
 @classmethod
 def setUpClass(cls):
  cls.temp=tempfile.TemporaryDirectory();cls.exe=pathlib.Path(cls.temp.name)/'transport'
  source=pathlib.Path(cls.temp.name)/'test.cpp'
  source.write_text((ROOT/'tests/pip_transport_loopback.cpp').read_text().replace('"displaysink_transport.hpp"','"displaysink_runtime.hpp"'))
  subprocess.run(['c++','-std=c++98','-Wall','-Wextra','-Werror','-I'+str(ROOT/'tools/dual_display_20261212'),str(source),'-o',str(cls.exe)],check=True)
 def offer(self):
  # Valid SD OfferService, two endpoint options, no subscription grant.
  p=bytearray(self.sub);p[24]=1;p[27]=0x10;p[36:40]=bytes(4);return bytes(p)
 def test_periodic_offer_does_not_close_active_subscription(self):
  self.udp.sendto(acknowledgment(self.sub),self.sender);self.conn.sendall(event());self.assertEqual(self.receive_exact(18),completion(1))
  self.udp.sendto(self.offer(),self.sender);time.sleep(.08);self.assertIsNone(self.proc.poll())
  self.conn.shutdown(2);self.unsubscribe()
 def test_offer_does_not_grant_lease_or_complete_selection(self):
  self.conn.sendall(event());self.udp.sendto(self.offer(),self.sender);self.conn.settimeout(.1)
  with self.assertRaises(TimeoutError):self.conn.recv(18)
  self.udp.sendto(acknowledgment(self.sub),self.sender);self.conn.settimeout(2);self.assertEqual(self.receive_exact(18),completion(1))
 def test_bad_offer_option_reference_is_refused(self):
  p=bytearray(self.offer());p[25]=127;self.udp.sendto(p,self.sender);self.unsubscribe();self.proc.communicate(timeout=2);self.assertIsNotNone(self.proc.returncode)
 def test_zero_uses_owned_continuous_lifetime(self):
  p=subprocess.Popen([str(self.exe),str(self.tcp.getsockname()[1]),str(self.udp.getsockname()[1]),'0'],stdout=subprocess.PIPE,text=True)
  c,_=self.tcp.accept()
  try:
   packet,_=self.udp.recvfrom(2048);self.assertEqual(discovery(packet)['ttl'],3)
   c.close();out,_=p.communicate(timeout=3);self.assertEqual(p.returncode,0);self.assertIn('TRANSPORT_CLOSED',out)
  finally:
   c.close()
   if p.poll() is None:p.terminate();p.communicate(timeout=2)
# Do not execute the imported base class a second time.
del Original
if __name__=='__main__':unittest.main()
