import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.license_manager import LicenseManager

lm = LicenseManager()

print("Testing hardware fingerprint stability...")
print("Generating fingerprint 10 times:")
print()

fingerprints = []
for i in range(10):
    fp = lm.get_hardware_fingerprint()
    fingerprints.append(fp)
    print(f"{i+1}. {fp}")

print()
unique_fps = set(fingerprints)
if len(unique_fps) == 1:
    print("RESULT: STABLE - All fingerprints are identical")
else:
    print(f"RESULT: UNSTABLE - Found {len(unique_fps)} different fingerprints!")
    print("Unique fingerprints:")
    for fp in unique_fps:
        print(f"  - {fp}")
