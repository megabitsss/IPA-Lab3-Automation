import pytest
from netmiko import ConnectHandler

R1 = {
    'device_type': 'cisco_ios',
    'host': '172.31.109.4',
    'username': 'admin',
    'use_keys': True,
    'key_file': './id_rsa'
}

R2 = {
    'device_type': 'cisco_ios',
    'host': '172.31.109.5',
    'username': 'admin',
    'use_keys': True,
    'key_file': './id_rsa'
}

S1 = {
    'device_type': 'cisco_ios',
    'host': '172.31.109.3',
    'username': 'admin',
    'use_keys': True,
    'key_file': './id_rsa'
}

def get_parsed_descriptions(device):
    """Utility function to fetch interface descriptions via TextFSM."""
    with ConnectHandler(**device) as ssh:
        res = ssh.send_command("show interfaces description", use_textfsm=True)
        desc_dict = {}
        if isinstance(res, list):
            for item in res:
                port = item.get('port', '')
                desc = item.get('descrip') or item.get('description') or ''
                
                desc_dict[port] = desc
                short_port = port.replace('GigabitEthernet', 'Gi').replace('Gig', 'Gi')
                desc_dict[short_port] = desc
                
        return desc_dict

def test_r1_interface_descriptions():
    desc_map = get_parsed_descriptions(R1)
    
    # R1 G0/1 connects to PC
    r1_g1 = desc_map.get("Gi0/1") or desc_map.get("GigabitEthernet0/1", "")
    assert "Connect to PC" in r1_g1

    # R1 G0/2 connects to R2
    r1_g2 = desc_map.get("Gi0/2") or desc_map.get("GigabitEthernet0/2", "")
    assert "Connect to" in r1_g2 and "R2" in r1_g2.upper()

def test_r2_interface_descriptions():
    desc_map = get_parsed_descriptions(R2)
    
    # R2 G0/1 connects to R1
    r2_g1 = desc_map.get("Gi0/1") or desc_map.get("GigabitEthernet0/1", "")
    assert "Connect to" in r2_g1 and "R1" in r2_g1.upper()

    # R2 G0/2 connects to S1
    r2_g2 = desc_map.get("Gi0/2") or desc_map.get("GigabitEthernet0/2", "")
    assert "Connect to" in r2_g2 and "S1" in r2_g2.upper()

    # R2 G0/3 connects to WAN
    r2_g3 = desc_map.get("Gi0/3") or desc_map.get("GigabitEthernet0/3", "")
    assert r2_g3 == "Connect to WAN"

def test_s1_interface_descriptions():
    desc_map = get_parsed_descriptions(S1)
    
    # S1 G0/1 connects to R2
    s1_g01 = desc_map.get("Gi0/1") or desc_map.get("GigabitEthernet0/1", "")
    assert "Connect to" in s1_g01 and "R2" in s1_g01.upper()

    # S1 G1/1 connects to PC
    s1_g11 = desc_map.get("Gi1/1") or desc_map.get("GigabitEthernet1/1", "")
    assert "Connect to PC" in s1_g11