#!/usr/bin/env python3
"""
7COM2008 Wireless, Mobile and Cloud Networking - TASK 1
Student ID : 25094734
UDP port   : 5571       (from the module allocation list)

Wi-Fi network for Figure 1 of the brief, emulated with Mininet-WiFi:
  * 2 access points (AP1, AP2), model D-Link DI524, WPA2, password = student ID,
    failMode = standalone, joined by ONE wired link (linear topology).
  * AP1 uses channel 1 and AP2 uses channel 11, so the two cells do not overlap
    in frequency (1, 6 and 11 are the only non-overlapping 2.4 GHz channels).
  * 2 stations on a Class C private network 192.168.10.0/24:
        STA1 - mobile handheld device that starts in AP1's cell
        UDP  - laptop that stays in AP2's cell (UDP server)
  * STA1 moves from AP1's cell to AP2's cell between t = 10 s and t = 20 s.
    Distance = 45 m in 10 s = 4.5 m/s, which lies inside min_v = 1 / max_v = 5.

Run (inside the Mininet-WiFi VM):
    sudo python3 task1_wifi_mobility.py
Clean up afterwards if anything is left over:
    sudo mn -c
"""

from mininet.log import setLogLevel, info
from mn_wifi.net import Mininet_wifi
from mn_wifi.cli import CLI

STUDENT_ID = '25094734'          # used as the WPA2 password on every node
SSID = 'UH-WiFi-25094734'        # one ESS (same SSID on both APs) so STA1 can roam


def topology():
    "Create the Task 1 Wi-Fi network"

    # No controller: the APs run with failMode='standalone', so Open vSwitch
    # behaves as a normal learning switch and forwards traffic by itself.
    net = Mininet_wifi(controller=None)

    info('*** Creating access points\n')
    ap1 = net.addAccessPoint('ap1', mac='00:00:00:00:01:01',
                             ssid=SSID, mode='g', channel='1',
                             model='DI524', range=30,
                             position='30,50,0',
                             #encrypt='wpa2', passwd=STUDENT_ID,
                             wpa_key_mgmt='WPA-PSK',
                             failMode='standalone')
    ap2 = net.addAccessPoint('ap2', mac='00:00:00:00:01:02',
                             ssid=SSID, mode='g', channel='11',
                             model='DI524', range=30,
                             position='80,50,0',
                             #encrypt='wpa2', passwd=STUDENT_ID,
                             wpa_key_mgmt='WPA-PSK',
                             failMode='standalone')

    info('*** Creating stations (Class C private addresses)\n')
    sta1 = net.addStation('sta1', mac='00:00:00:00:00:01',
                          ip='192.168.10.1/24', range=20,
                          position='30,40,0',
                          # no fixed position: STA1 is a mobile node, its
                          # start/end positions are set in net.mobility()
                          #encrypt='wpa2', passwd=STUDENT_ID
                         )
    udp = net.addStation('UDP', mac='00:00:00:00:00:02',
                         ip='192.168.10.2/24', range=20,
                         position='85,40,0',
                         #encrypt='wpa2', passwd=STUDENT_ID
                        )

    info('*** Configuring the propagation model\n')
    net.setPropagationModel(model='logDistance', exp=4)

    info('*** Configuring Wi-Fi nodes\n')
    net.configureNodes()

    info('*** Creating the wired link AP1 <-> AP2 (linear topology)\n')
    net.addLink(ap1, ap2)

    info('*** Drawing the Mininet-WiFi GUI\n')
    net.plotGraph(min_x=0, min_y=0, max_x=120, max_y=100)

    info('*** Configuring mobility for STA1 (t = 10 s to 20 s)\n')
    # ac_method='ssf' = Strongest Signal First: STA1 hands over to the AP
    # with the strongest signal as it moves.
    net.startMobility(time=0, min_v=1, max_v=5, ac_method='ssf')
    net.mobility(sta1, 'start', time=10, position='30,40,0')   # inside AP1 cell
    net.mobility(sta1, 'stop', time=20, position='75,40,0')    # inside AP2 cell
    net.stopMobility(time=21)

    info('*** Starting the network\n')
    net.build()
    ap1.start([])          # empty list = no controller (standalone mode)
    ap2.start([])

    info('\n*** Useful commands (type them at the mininet-wifi> prompt)\n'
         '  sta1 iw dev sta1-wlan0 link            -> AP that STA1 is connected to\n'
         '  py sta1.wintfs[0].associatedTo        -> same, from Mininet-WiFi\n'
         '  sta1 ping -c 5 UDP                    -> ICMP test STA1 -> UDP\n'
         '  UDP ping -c 5 sta1                    -> ICMP test UDP -> STA1\n'
         '  xterm sta1 UDP                        -> open terminals for iperf\n'
         '  UDP  : iperf -s -u -p 5571 -i 1\n'
         '  sta1 : iperf -c 192.168.10.2 -u -p 5571 -b 10M -t 120 -i 1\n\n')

    CLI(net)

    info('*** Stopping the network\n')
    net.stop()


if __name__ == '__main__':
    setLogLevel('info')
    topology()
