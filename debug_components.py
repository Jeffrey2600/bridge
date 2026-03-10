import sys
import os
import platform
import subprocess
import hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def run_command(cmd_list):
    try:
        result = subprocess.run(
            cmd_list,
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            return result.stdout.strip()
        else:
            return f"ERROR: {result.stderr}"
    except Exception as e:
        return f"EXCEPTION: {str(e)}"

print("=== Fingerprint Component Debug ===")

# 1. CPU
print(f"1. CPU: {platform.processor()}")

# 2. Motherboard
print("2. Motherboard Serial:")
mb_out = run_command(['wmic', 'baseboard', 'get', 'serialnumber'])
print(f"   Raw: {mb_out}")

# 3. MAC
print("3. MAC Address:")
mac_out = run_command(['getmac', '/fo', 'csv', '/nh'])
print(f"   Raw: {mac_out}")

# 4. Disk
print("4. Disk Serial:")
disk_out = run_command(['wmic', 'diskdrive', 'where', 'index=0', 'get', 'serialnumber'])
print(f"   Raw: {disk_out}")

# 5. UUID
print("5. UUID:")
uuid_out = run_command(['wmic', 'csproduct', 'get', 'uuid'])
print(f"   Raw: {uuid_out}")

# 6. Hostname
print(f"6. Hostname: {platform.node()}")

print("\n=== Current License Manager Logic Output ===")
from utils.license_manager import LicenseManager
lm = LicenseManager()
fp = lm.get_hardware_fingerprint()
print(f"Final Fingerprint: {fp}")
