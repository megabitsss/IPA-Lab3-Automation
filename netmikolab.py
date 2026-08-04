from netmiko import ConnectHandler

s1_device = {
    'device_type': 'cisco_ios',
    'host': '172.31.109.3',
    'username': 'admin',
    'use_keys': True,
    'key_file': './id_rsa'
}

r1_device = {
    'device_type': 'cisco_ios',
    'host': '172.31.109.4',
    'username': 'admin',
    'use_keys': True,
    'key_file': './id_rsa'
}

r2_device = {
    'device_type': 'cisco_ios',
    'host': '172.31.109.5',
    'username': 'admin',
    'use_keys': True,
    'key_file': './id_rsa'
}

all_devices = [s1_device, r1_device, r2_device]

s1_cmds = ['vlan 101',
           'interface range g0/1, g1/1',
            'switchport mode access',
            'switchport access vlan 101']

r1_cmds = [
    "ip domain lookup",
    "ip dns server",
    "interface loopback 0",
    "vrf forwarding Control-Data",
    "ip address 1.1.1.1 255.255.255.255",
    "no shutdown",
    "exit",
    "router ospf 1 vrf Control-Data",
    "network 172.31.109.32 0.0.0.15 area 0",
    "network 172.31.109.16 0.0.0.15 area 0",
    "network 1.1.1.1 0.0.0.0 area 0",
]

r2_cmds = [
    "ip domain lookup",
    "ip dns server",
    # --- Loopback 0 ---
    "interface loopback 0",
    "vrf forwarding Control-Data",
    "ip address 2.2.2.2 255.255.255.255",
    "no shutdown",
    "exit",
    # --- OSPF ---
    "router ospf 1 vrf Control-Data",
    "default-information originate",
    "network 172.31.109.16 0.0.0.15 area 0",
    "network 172.31.109.64 0.0.0.15 area 0",
    "network 2.2.2.2 0.0.0.0 area 0",
    "exit",
    # --- Inside Interfaces ---
    "interface GigabitEthernet0/1",
    "vrf forwarding Control-Data",
    "ip nat inside",
    "exit",
    "interface GigabitEthernet0/2",
    "vrf forwarding Control-Data",
    "ip nat inside",
    "exit",
    # --- Outside Interface ---
    "interface GigabitEthernet0/3",
    "ip nat outside",
    "exit",
    # --- NAT ACL & Overload ---
    "ip access-list standard ALLOW_NAT",
    "permit any",
    "exit",
    "ip nat inside source list ALLOW_NAT interface GigabitEthernet0/3 vrf Control-Data overload",
]

acl_cmds = [
    "ip access-list standard ALLOW_MANAGEMENT",
    "permit 172.31.109.0 0.0.0.15",
    "permit 10.30.6.0 0.0.1.255",
    "deny any",
    "exit",
    "line vty 0 4",
    "access-class ALLOW_MANAGEMENT in",
    "exit",
]

remove_dns_cmds = [
    "no ip name-server vrf Control-Data 8.8.8.8",
    "no ip name-server vrf Control-Data 8.8.4.4",
    "no ip name-server 8.8.8.8",
    "no ip name-server 8.8.4.4",
]

with ConnectHandler(**s1_device) as ssh: #ปิด session ให้อัตโนมัติด้วย
    # ssh.enable() #เหมือนกับการพิมพ์ enable ไปเลย
    print(ssh.send_config_set(s1_cmds)) #เข้าไปใน global config เลย
    ssh.save_config() #เหมือนพิมพ์ wr

with ConnectHandler(**r1_device) as ssh:
    print(ssh.send_config_set(r1_cmds))
    ssh.save_config()

with ConnectHandler(**r2_device) as ssh:
    print(ssh.send_config_set(r2_cmds))
    ssh.save_config()

print(f"\nACL for all devices!")
for device in all_devices:
    print(f"This is device {device['host']}")
    with ConnectHandler(**device) as ssh:
        print(ssh.send_config_set(acl_cmds))
        ssh.save_config()


# with ConnectHandler(**r1_device) as ssh:
#     print(ssh.send_config_set(remove_dns_cmds))
#     ssh.save_config()

# with ConnectHandler(**r2_device) as ssh:
#     print(ssh.send_config_set(remove_dns_cmds))
#     ssh.save_config()