#!/usr/bin/env python3
"""
7COM2008 Wireless, Mobile and Cloud Networking - TASK 2
Student ID : 25094734
TCP pair   : client H6  ->  server Server 2, TCP port 1115 (allocation list)

Campus network for Figure 2 of the brief, controlled by ONOS:
  * one switch in every lecture room (A-F) and one in the server room
    = 7 OpenFlow 1.3 switches connected in a RING:
        A(s1) - B(s2) - C(s3) - D(s4) - Server room(s7) - F(s6) - E(s5) - back to A(s1)
    The ring joins the old building (A-D), the server room and the new
    building (E, F); if any one link fails there is still a path.
  * one PC in every lecture room (h1-h6) and two servers in the server room
  * every host is on the Class B private network 172.16.0.0/16
  * ONOS is used as a REMOTE controller (OpenFlow port 6653).

Before running, in the ONOS CLI activate:
    app activate org.onosproject.openflow
    app activate org.onosproject.fwd
Run (inside the VM that has Mininet):
    sudo python3 task2_onos_ring.py                 # ONOS on 127.0.0.1
    sudo python3 task2_onos_ring.py 172.17.0.2      # ONOS in Docker (its IP)
"""

import sys
from mininet.net import Mininet
from mininet.node import RemoteController, OVSSwitch
from mininet.link import TCLink
from mininet.cli import CLI
from mininet.log import setLogLevel, info

ONOS_IP = sys.argv[1] if len(sys.argv) > 1 else '127.0.0.1'
ONOS_PORT = 6653


def campus():
    "Create the Task 2 ring topology"
    net = Mininet(controller=None, switch=OVSSwitch, link=TCLink,
                  autoSetMacs=False)

    info('*** Adding the ONOS remote controller at %s:%d\n'
         % (ONOS_IP, ONOS_PORT))
    c0 = net.addController('c0', controller=RemoteController,
                           ip=ONOS_IP, port=ONOS_PORT)

    info('*** Adding one switch per room (OpenFlow 1.3)\n')
    s1 = net.addSwitch('s1', dpid='0000000000000001', protocols='OpenFlow13')  # Lecture Room A
    s2 = net.addSwitch('s2', dpid='0000000000000002', protocols='OpenFlow13')  # Lecture Room B
    s3 = net.addSwitch('s3', dpid='0000000000000003', protocols='OpenFlow13')  # Lecture Room C
    s4 = net.addSwitch('s4', dpid='0000000000000004', protocols='OpenFlow13')  # Lecture Room D
    s5 = net.addSwitch('s5', dpid='0000000000000005', protocols='OpenFlow13')  # Lecture Room E
    s6 = net.addSwitch('s6', dpid='0000000000000006', protocols='OpenFlow13')  # Lecture Room F
    s7 = net.addSwitch('s7', dpid='0000000000000007', protocols='OpenFlow13')  # Server Room

    info('*** Adding PCs and servers (Class B 172.16.0.0/16)\n')
    h1 = net.addHost('h1', ip='172.16.1.1/16', mac='00:00:00:00:00:11')   # Room A
    h2 = net.addHost('h2', ip='172.16.1.2/16', mac='00:00:00:00:00:12')   # Room B
    h3 = net.addHost('h3', ip='172.16.1.3/16', mac='00:00:00:00:00:13')   # Room C
    h4 = net.addHost('h4', ip='172.16.1.4/16', mac='00:00:00:00:00:14')   # Room D
    h5 = net.addHost('h5', ip='172.16.2.5/16', mac='00:00:00:00:00:15')   # Room E
    h6 = net.addHost('h6', ip='172.16.2.6/16', mac='00:00:00:00:00:16')   # Room F
    server1 = net.addHost('server1', ip='172.16.10.1/16', mac='00:00:00:00:00:21')
    server2 = net.addHost('server2', ip='172.16.10.2/16', mac='00:00:00:00:00:22')

    info('*** Host-to-switch links (100 Mbit/s access links)\n')
    net.addLink(h1, s1, bw=100)
    net.addLink(h2, s2, bw=100)
    net.addLink(h3, s3, bw=100)
    net.addLink(h4, s4, bw=100)
    net.addLink(h5, s5, bw=100)
    net.addLink(h6, s6, bw=100)
    net.addLink(server1, s7, bw=100)
    net.addLink(server2, s7, bw=100)

    info('*** Ring backbone links (100 Mbit/s)\n')
    net.addLink(s1, s2, bw=100)   # Room A - Room B   (old building)
    net.addLink(s2, s3, bw=100)   # Room B - Room C   (old building)
    net.addLink(s3, s4, bw=100)   # Room C - Room D   (old building)
    net.addLink(s4, s7, bw=100)   # Room D - Server room
    net.addLink(s7, s6, bw=100)   # Server room - Room F (new building)
    net.addLink(s6, s5, bw=100)   # Room F - Room E   (new building)
    net.addLink(s5, s1, bw=100)   # Room E - Room A   (closes the ring)

    info('*** Starting the network\n')
    net.build()
    c0.start()
    for sw in (s1, s2, s3, s4, s5, s6, s7):
        sw.start([c0])

    info('\n*** Wait ~10 s for ONOS to learn the topology, then try:\n'
         '  pingall\n'
         '  xterm h6 server2\n'
         '  server2: iperf -s -p 1115 -i 1\n'
         '  h6     : iperf -c 172.16.10.2 -p 1115 -t 120 -i 1\n'
         '  ONOS GUI: http://%s:8181/onos/ui  (user onos / rocks)\n\n'
         % ONOS_IP)
    CLI(net)

    info('*** Stopping the network\n')
    net.stop()


if __name__ == '__main__':
    setLogLevel('info')
    campus()
