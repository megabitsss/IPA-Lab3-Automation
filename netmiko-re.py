import re
from netmiko import ConnectHandler

# ข้อมูลการเชื่อมต่ออุปกรณ์ R1 และ R2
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

routers = [('R1', r1_device), ('R2', r2_device)]

# ---------------------------------------------------------
# REGULAR EXPRESSIONS PATTERNS
# ---------------------------------------------------------
# 1. Regex หา Router Uptime จาก 'show version'
# ตัวอย่าง Output: "R1 uptime is 2 hours, 15 minutes" -> ดึง "2 hours, 15 minutes"
uptime_pattern = re.compile(r"uptime is\s+(.+)")

# 2. Regex หา Active Interface จาก 'show ip interface brief'
# ตรวจจับบรรทัดที่ Status และ Protocol เป็น 'up' ทั้งคู่
# Group 1 = Interface Name, Group 2 = IP Address
active_int_pattern = re.compile(r"^(\S+)\s+(\S+)\s+\w+\s+\w+\s+up\s+up", re.MULTILINE)

# ---------------------------------------------------------
# MAIN EXECUTION
# ---------------------------------------------------------
for name, device in routers:
    print(f"\n{'='*25} {name} ({device['host']}) {'='*25}")
    try:
        with ConnectHandler(**device) as ssh:
            # --- Step 1: ดึง Router Uptime ---
            ver_output = ssh.send_command("show version")
            uptime_match = uptime_pattern.search(ver_output)
            router_uptime = uptime_match.group(1).strip() if uptime_match else "Unknown"

            # --- Step 2: ดึง Active Interfaces ---
            ip_int_output = ssh.send_command("show ip interface brief")
            active_interfaces = active_int_pattern.findall(ip_int_output)

            # --- Step 3: แสดงผลลัพธ์ ---
            print(f"⏱️ Router Uptime : {router_uptime}\n")
            print(f"{'Interface':<25} {'IP Address':<15} {'Status':<10}")
            print("-" * 52)

            if active_interfaces:
                for intf, ip in active_interfaces:
                    print(f"{intf:<25} {ip:<15} {'up/up':<10}")
            else:
                print("No active interfaces found.")

    except Exception as e:
        print(f"❌ Failed to connect to {name}: {e}")