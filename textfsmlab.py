import re
from netmiko import ConnectHandler

# Device Inventory ที่แก้ไขตาม Topology จริง
devices = {
    'R1': {
        'device_type': 'cisco_ios',
        'host': '172.31.109.4',
        'username': 'admin',
        'use_keys': True,
        'key_file': './id_rsa',
        'pc_interfaces': ['GigabitEthernet0/1'],
        'wan_interfaces': []
    },
    'R2': {
        'device_type': 'cisco_ios',
        'host': '172.31.109.5',
        'username': 'admin',
        'use_keys': True,
        'key_file': './id_rsa',
        'pc_interfaces': [],
        'wan_interfaces': ['GigabitEthernet0/3']
    },
    'S1': {
        'device_type': 'cisco_ios',
        'host': '172.31.109.3',
        'username': 'admin',
        'use_keys': True,
        'key_file': './id_rsa',
        'pc_interfaces': ['GigabitEthernet1/1'],  # เอา GigabitEthernet0/1 ออก เพื่อไม่ให้ทับ CDP port
        'wan_interfaces': []
    }
}

def normalize_interface(intf_name):
    """แปลงชื่อ Interface ให้เป็นฟอร์แมตมาตรฐานไม่มี space"""
    if not intf_name:
        return ""
    clean_name = intf_name.replace(" ", "")
    clean_name = re.sub(r'^Gig(?:abitEthernet)?', 'GigabitEthernet', clean_name, flags=re.IGNORECASE)
    clean_name = re.sub(r'^Fa(?:stEthernet)?', 'FastEthernet', clean_name, flags=re.IGNORECASE)
    clean_name = re.sub(r'^Eth(?:ernet)?', 'Ethernet', clean_name, flags=re.IGNORECASE)
    clean_name = re.sub(r'^Te(?:nGigabitEthernet)?', 'TenGigabitEthernet', clean_name, flags=re.IGNORECASE)
    return clean_name

def generate_interface_configs(ssh, pc_ports, wan_ports):
    config_cmds = []
    configured_ports = set()
    
    # 1. Parse CDP neighbors
    cdp_neighbors = ssh.send_command("show cdp neighbors", use_textfsm=True)
    if isinstance(cdp_neighbors, list):
        for neighbor in cdp_neighbors:
            raw_local_intf = neighbor.get('local_interface')
            remote_device = (
                neighbor.get('neighbor_name') or 
                neighbor.get('neighbor') or 
                neighbor.get('destination_host') or 
                neighbor.get('device_id')
            )
            raw_remote_intf = neighbor.get('neighbor_interface') or neighbor.get('port_id')
            
            if not remote_device or not raw_local_intf or not raw_remote_intf:
                continue
            
            local_intf = normalize_interface(raw_local_intf)
            remote_intf = normalize_interface(raw_remote_intf)
            remote_device_short = str(remote_device).split('.')[0].upper()
            
            description = f"Connect to {remote_intf} of {remote_device_short}"
            
            config_cmds.extend([
                f"interface {local_intf}",
                f"description {description}",
                "exit"
            ])
            configured_ports.add(local_intf)
            
    # 2. Add PC connection descriptions (ข้ามพอร์ตที่ตั้งค่าจาก CDP ไปแล้ว)
    for port in pc_ports:
        norm_port = normalize_interface(port)
        if norm_port not in configured_ports:
            config_cmds.extend([
                f"interface {norm_port}",
                "description Connect to PC",
                "exit"
            ])

    # 3. Add WAN connection descriptions (ข้ามพอร์ตที่ตั้งค่าจาก CDP ไปแล้ว)
    for port in wan_ports:
        norm_port = normalize_interface(port)
        if norm_port not in configured_ports:
            config_cmds.extend([
                f"interface {norm_port}",
                "description Connect to WAN",
                "exit"
            ])
        
    return config_cmds

def main():
    for dev_name, dev_info in devices.items():
        print(f"\nProcessing {dev_name} ({dev_info['host']})...")
        conn_params = {k: v for k, v in dev_info.items() if k not in ['pc_interfaces', 'wan_interfaces']}
        
        with ConnectHandler(**conn_params) as ssh:
            cmds = generate_interface_configs(
                ssh, 
                dev_info['pc_interfaces'], 
                dev_info['wan_interfaces']
            )
            
            if cmds:
                print(f"Applying descriptions on {dev_name}:")
                for c in cmds:
                    print(f"  {c}")
                
                ssh.send_config_set(cmds)
                ssh.save_config()
                print(f"[{dev_name}] Configured successfully.")

if __name__ == "__main__":
    main()