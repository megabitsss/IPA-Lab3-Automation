import paramiko
import os

# 1. Define your connection variables
# For the lab, you will likely loop through a list of IPs for R0-R2 and S0-S1
hostname = '172.31.109.1'  # Replace with your device's IP (e.g., R0's IP)
devices = ['172.31.109.1', '172.31.109.2', '172.31.109.3', '172.31.109.4', '172.31.109.5']
username = 'admin'

# Define the path to your private key (matches the public key put on the router)
# os.path.expanduser expands '~' to your actual home directory (สร้าง directory เก็บ private key)
key_filepath = r"D:\Cave\IPA-Lab2\id_rsa" #เอา puttygen convert ให้มันเป็น openssh ก่อน 

# 2. Initialize the SSH client (สร้าง object)
client = paramiko.SSHClient()

# Automatically add the device's host key (useful for lab environments to avoid prompt errors)
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())


for device in devices:
    client.connect(device, username=username, key_filename=key_filepath)

    stdin, stdout, stderr = client.exec_command("show running-config") #input ที่ส่งให้ router, output ที่รับมา, error ที่พบ
    output = stdout.read().decode('UTF-8') #แปลงจาก byte -> ascii (read อ่าน byre, decode แปลง byte)

    print(f'{device}\n{output}\n')

    if device == '172.31.109.1':
        #Save config ของ R0 ไว้
        with open('R0_running_config.txt', 'w') as f:
            f.write(output)
    client.close()

# try:
#     # 3. Load the private key
#     private_key = paramiko.RSAKey.from_private_key_file(key_filepath)

#     # 4. Connect to the device using the private key (no password required)
#     print(f"Connecting to {hostname}...")
#     client.connect(hostname=hostname, username=username, pkey=private_key)
#     print("Connection successful!")

#     # 5. Execute a command 
#     # (In your lab, you need the running-config for R0)
#     stdin, stdout, stderr = client.exec_command('show running-config')
    
#     # Read and decode the output
#     output = stdout.read().decode('utf-8')
    
#     # Print a snippet of the output to verify it worked
#     print("\n--- Command Output ---")
#     print(output[:300]) 
#     print("...\n----------------------")

# except paramiko.AuthenticationException:
#     print("Authentication failed. Check if the public key is correctly configured on the router.")
# except Exception as e:
#     print(f"An error occurred: {e}")

# finally:
#     # 6. Always close the connection when done
#     client.close()
#     print("Connection closed.")