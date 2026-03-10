"""
Comprehensive diagnostic tool for license activation issues
"""
import sys
import os
import json
import base64
import hashlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.license_manager import LicenseManager, LICENSE_FILE

def diagnose():
    lm = LicenseManager()
    
    with open("diagnosis.txt", "w", encoding="utf-8") as f:
        f.write("=" * 70 + "\n")
        f.write("LICENSE ACTIVATION DIAGNOSTIC TOOL\n")
        f.write("=" * 70 + "\n\n")
        
        # Check 1: Hardware Fingerprint Stability
        f.write("CHECK 1: Hardware Fingerprint Stability\n")
        f.write("-" * 70 + "\n")
        
        fingerprints = []
        for i in range(5):
            fp = lm.get_hardware_fingerprint()
            fingerprints.append(fp)
            f.write(f"Run {i+1}: {fp}\n")
        
        if len(set(fingerprints)) == 1:
            f.write("RESULT: ✓ Hardware fingerprint is STABLE\n")
        else:
            f.write("RESULT: ✗ Hardware fingerprint is UNSTABLE!\n")
            f.write("This is the problem! Fingerprint changes between runs.\n")
        
        f.write("\n")
        
        # Check 2: License File Exists?
        f.write("CHECK 2: License File Status\n")
        f.write("-" * 70 + "\n")
        f.write(f"License file path: {LICENSE_FILE}\n")
        
        if os.path.exists(LICENSE_FILE):
            f.write("RESULT: ✓ License file EXISTS\n")
            
            # Try to load it
            license_data = lm.load_license()
            if license_data:
                f.write("License file is VALID and can be loaded\n")
                f.write(f"Customer: {license_data.get('customer_name')}\n")
                f.write(f"Stored Fingerprint: {license_data.get('hardware_fingerprint')}\n")
                f.write(f"Stored Activation Code: {license_data.get('activation_code')}\n")
                f.write(f"Master Key: {license_data.get('master_key')}\n")
            else:
                f.write("License file exists but is INVALID or corrupted\n")
        else:
            f.write("RESULT: ✗ License file does NOT exist\n")
        
        f.write("\n")
        
        # Check 3: Test Activation Flow
        f.write("CHECK 3: Test Activation Flow\n")
        f.write("-" * 70 + "\n")
        
        test_master_key = "TEST_KEY_123"
        current_fp = lm.get_hardware_fingerprint()
        
        f.write(f"Current Fingerprint: {current_fp}\n")
        f.write(f"Test Master Key: {test_master_key}\n")
        
        # Generate code
        test_code = lm.generate_activation_code(current_fp, test_master_key)
        f.write(f"Generated Code: {test_code}\n")
        
        # Validate immediately
        is_valid = lm.validate_activation_code(test_code, test_master_key)
        f.write(f"Immediate Validation: {is_valid}\n")
        
        if is_valid:
            f.write("RESULT: ✓ Activation validation works correctly\n")
        else:
            f.write("RESULT: ✗ Activation validation FAILED\n")
            f.write("This indicates a bug in the validation logic!\n")
            
            # Debug the validation
            expected_code = lm.generate_activation_code(current_fp, test_master_key)
            input_clean = test_code.replace('-', '').replace(' ', '').upper()
            expected_clean = expected_code.replace('-', '').replace(' ', '').upper()
            
            f.write(f"Input (clean): {input_clean}\n")
            f.write(f"Expected (clean): {expected_clean}\n")
            f.write(f"Match: {input_clean == expected_clean}\n")
        
        f.write("\n")
        
        # Check 4: If license file exists, validate it
        if os.path.exists(LICENSE_FILE):
            f.write("CHECK 4: Validate Existing License\n")
            f.write("-" * 70 + "\n")
            
            license_data = lm.load_license()
            if license_data:
                stored_fp = license_data.get('hardware_fingerprint')
                stored_code = license_data.get('activation_code')
                stored_key = license_data.get('master_key')
                
                f.write(f"Stored Fingerprint: {stored_fp}\n")
                f.write(f"Current Fingerprint: {current_fp}\n")
                f.write(f"Fingerprints Match: {stored_fp == current_fp}\n\n")
                
                # Try to validate with stored credentials
                is_valid = lm.validate_activation_code(stored_code, stored_key)
                f.write(f"Validation with stored credentials: {is_valid}\n")
                
                if not is_valid:
                    f.write("\nPROBLEM FOUND: Stored activation code doesn't validate!\n")
                    f.write("Possible causes:\n")
                    f.write("1. Hardware fingerprint has changed\n")
                    f.write("2. License was generated on a different machine\n")
                    f.write("3. Bug in validation logic\n")
            
            f.write("\n")
        
        # Summary
        f.write("=" * 70 + "\n")
        f.write("SUMMARY\n")
        f.write("=" * 70 + "\n")
        f.write("Check the results above to identify the issue.\n")
        f.write("Common problems:\n")
        f.write("1. Unstable hardware fingerprint\n")
        f.write("2. License generated on different machine\n")
        f.write("3. Existing license file from previous test\n")
        f.write("4. Bug in validation logic\n")
    
    print("Diagnosis complete! Check diagnosis.txt for results.")

if __name__ == "__main__":
    diagnose()
