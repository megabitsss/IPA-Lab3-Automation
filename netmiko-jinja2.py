from netmiko import ConnectHandler
from jinja2 import Template

# =========================================================
# 1. SSH DEVICE CONNECTION DETAILS
# =========================================================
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

# =========================================================
# 2. JINJA2 TEMPLATES
# =========================================================
s1_template_str = """
vlan {{ vlan_id }}
exit
interface range {{ access_ports }}
 switchport mode access
 switchport access vlan {{ vlan_id }}
 exit
"""

r1_template_str = """
ip domain lookup
ip dns server
ip name-server vrf {{ vrf_name }} {{ dns_server }}
interface loopback 0
 vrf forwarding {{ vrf_name }}
 ip address {{ loopback_ip }} 255.255.255.255
 no shutdown
 exit
router ospf {{ ospf_proc }} vrf {{ vrf_name }}
{% for net in ospf_networks %}
 network {{ net.network }} {{ net.wildcard }} area {{ net.area }}
{% endfor %}
 exit
"""

r2_template_str = """
ip domain lookup
ip dns server
ip name-server vrf {{ vrf_name }} {{ dns_server }}
interface loopback 0
 vrf forwarding {{ vrf_name }}
 ip address {{ loopback_ip }} 255.255.255.255
 no shutdown
 exit
ip route vrf {{ vrf_name }} 0.0.0.0 0.0.0.0 {{ default_gateway }} global
router ospf {{ ospf_proc }} vrf {{ vrf_name }}
 default-information originate
{% for net in ospf_networks %}
 network {{ net.network }} {{ net.wildcard }} area {{ net.area }}
{% endfor %}
 exit
{% for intf in inside_interfaces %}
interface {{ intf }}
 vrf forwarding {{ vrf_name }}
 ip nat inside
 exit
{% endfor %}
interface {{ outside_interface }}
 ip nat outside
 exit
ip access-list standard {{ nat_acl_name }}
 permit any
 exit
ip nat inside source list {{ nat_acl_name }} interface {{ outside_interface }} vrf {{ vrf_name }} overload
"""

acl_vty_template_str = """
ip access-list standard {{ acl_name }}
{% for subnet in permit_subnets %}
 permit {{ subnet.network }} {{ subnet.wildcard }}
{% endfor %}
 deny any
 exit
line vty 0 4
 access-class {{ acl_name }} in
 exit
"""

# =========================================================
# 3. DATA STRUCTURES FOR TEMPLATES
# =========================================================
s1_data = {
    'vlan_id': 101,
    'access_ports': 'g0/1, g1/1'
}

r1_data = {
    'vrf_name': 'Control-Data',
    'dns_server': '8.8.8.8',
    'loopback_ip': '1.1.1.1',
    'ospf_proc': 1,
    'ospf_networks': [
        {'network': '172.31.109.32', 'wildcard': '0.0.0.15', 'area': 0},
        {'network': '172.31.109.16', 'wildcard': '0.0.0.15', 'area': 0},
        {'network': '1.1.1.1', 'wildcard': '0.0.0.0', 'area': 0}
    ]
}

r2_data = {
    'vrf_name': 'Control-Data',
    'dns_server': '8.8.8.8',
    'loopback_ip': '2.2.2.2',
    'default_gateway': '192.168.42.1',
    'ospf_proc': 1,
    'ospf_networks': [
        {'network': '172.31.109.16', 'wildcard': '0.0.0.15', 'area': 0},
        {'network': '172.31.109.64', 'wildcard': '0.0.0.15', 'area': 0},
        {'network': '2.2.2.2', 'wildcard': '0.0.0.0', 'area': 0}
    ],
    'inside_interfaces': ['GigabitEthernet0/1', 'GigabitEthernet0/2'],
    'outside_interface': 'GigabitEthernet0/3',
    'nat_acl_name': 'ALLOW_NAT'
}

acl_vty_data = {
    'acl_name': 'ALLOW_MANAGEMENT',
    'permit_subnets': [
        {'network': '172.31.109.0', 'wildcard': '0.0.0.15'},
        {'network': '10.30.6.0', 'wildcard': '0.0.1.255'}
    ]
}

# =========================================================
# 4. RENDER TEMPLATES TO COMMAND LISTS
# =========================================================
def render_cmds(template_str, data):
    rendered = Template(template_str).render(data)
    # แปลงเป็น List ของคำสั่งโดยตัดบรรทัดว่างออก
    return [line.strip() for line in rendered.splitlines() if line.strip()]

s1_cmds = render_cmds(s1_template_str, s1_data)
r1_cmds = render_cmds(r1_template_str, r1_data)
r2_cmds = render_cmds(r2_template_str, r2_data)
vty_cmds = render_cmds(acl_vty_template_str, acl_vty_data)

# =========================================================
# 5. EXECUTION VIA NETMIKO
# =========================================================
print("Deploying configurations...")

with ConnectHandler(**s1_device) as ssh:
    print(f"[{s1_device['host']}] Configuring S1...")
    ssh.send_config_set(s1_cmds)
    ssh.save_config()

with ConnectHandler(**r1_device) as ssh:
    print(f"[{r1_device['host']}] Configuring R1...")
    ssh.send_config_set(r1_cmds)
    ssh.save_config()

with ConnectHandler(**r2_device) as ssh:
    print(f"[{r2_device['host']}] Configuring R2...")
    ssh.send_config_set(r2_cmds)
    ssh.save_config()

print("\nDeploying Management VTY ACLs to all devices...")
for device in all_devices:
    print(f"[{device['host']}] Applying VTY ACL...")
    with ConnectHandler(**device) as ssh:
        ssh.send_config_set(vty_cmds)
        ssh.save_config()

print("\nDeployment Completed Successfully!")