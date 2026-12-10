#!/usr/bin/env python3
"""
7COM2008 Wireless, Mobile and Cloud Networking - TASK 3
Student ID : 25094734

Cloud emulation for Figure 3 of the brief:
    h1 --+
         s1 ---- s2 ---- s3 ---- nat0 ---- Internet ---- render.com static site
    h2 --+
  * 3 switches in a line and 2 hosts, as in the figure
  * nat0 is Mininet's NAT node. It runs in the VM's root namespace, so it can
    reach the real Internet through the VM's own interface. It masquerades
    (iptables MASQUERADE) the 10.0.0.0/8 traffic of h1/h2.
  * h1 and h2 get nat0 (10.0.0.254) as their default gateway.
  * h1 and h2 get their own /etc/resolv.conf (nameserver 8.8.8.8) so they
    can resolve the render.com host name. The bind-mount happens only inside
    each host's own mount namespace, so the VM's real file is not changed.

Run (inside the Mininet VM, which must have Internet access):
    sudo python3 task3_cloud_nat.py
then at the prompt:
    xterm h1
    (in h1's xterm)  lynx https://<your-site>.onrender.com
"""

from mininet.net import Mininet
from mininet.node import OVSSwitch
from mininet.cli import CLI
from mininet.log import setLogLevel, info

SITE_URL = 'https://uh-cloud-25094734.onrender.com'   # <-- change to YOUR Render URL
DNS_SERVER = '8.8.8.8'


def cloud():
    "Create the Task 3 cloud topology"
    # No controller: switches in standalone mode act as learning switches.
    # This is safe because the three switches form a line (no loop).
    net = Mininet(controller=None, switch=OVSSwitch, ipBase='10.0.0.0/8')

    info('*** Adding 3 switches (standalone learning switches)\n')
    s1 = net.addSwitch('s1', failMode='standalone')
    s2 = net.addSwitch('s2', failMode='standalone')
    s3 = net.addSwitch('s3', failMode='standalone')

    info('*** Adding 2 hosts\n')
    h1 = net.addHost('h1', ip='10.0.0.1/8')
    h2 = net.addHost('h2', ip='10.0.0.2/8')

    info('*** Creating links h1,h2 - s1 - s2 - s3\n')
    net.addLink(h1, s1)
    net.addLink(h2, s1)
    net.addLink(s1, s2)
    net.addLink(s2, s3)

    info('*** Adding the NAT gateway to the Internet on s3\n')
    # addNAT() links nat0 to s3; configDefault() enables IP forwarding,
    # adds the iptables MASQUERADE rule and sets each host's default route.
    net.addNAT(name='nat0', connect=s3, ip='10.0.0.254/8').configDefault()

    info('*** Starting the network\n')
    net.start()

    info('*** Giving h1 and h2 a DNS server (%s)\n' % DNS_SERVER)
    for host in (h1, h2):
        resolv = '/tmp/%s-resolv.conf' % host.name
        host.cmd('echo "nameserver %s" > %s' % (DNS_SERVER, resolv))
        host.cmd('mount --bind %s /etc/resolv.conf' % resolv)

    info('\n*** Try these commands:\n'
         '  h1 ip route                 -> default via 10.0.0.254 (nat0)\n'
         '  h1 ping -c 3 8.8.8.8        -> Internet reachable by IP\n'
         '  h1 ping -c 3 google.com     -> DNS works\n'
         '  xterm h1\n'
         '  (h1 xterm) lynx %s\n'
         '  (h1 xterm) curl -s %s | head -20\n\n' % (SITE_URL, SITE_URL))
    CLI(net)

    info('*** Stopping the network\n')
    net.stop()


if __name__ == '__main__':
    setLogLevel('info')
    cloud()
