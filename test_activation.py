"""Test activation code generation and validation"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.license_manager import LicenseManager

def main():
    lm = LicenseManager()
    
    # Step 1: Get hardware fingerprint
    print("=" * 60)
    print("STEP 1: Hardware Fingerprint")
    print("=" * 60)
    fp = lm.get_hardware_fingerprint()
    print(f"Fingerprint: {fp}")
    print(f"Length: {len(fp)}")
    
    # Step 2: Generate activation code
    print("\n" + "=" * 60)
    print("STEP 2: Generate Activation Code")
    print("=" * 60)
    master_key = "TESTKEY123"
    print(f"Master Key: {master_key}")
    
    code = lm.generate_activation_code(fp, master_key)
    print(f"Activation Code: {code}")
    print(f"Code Length (with dashes): {len(code)}")
    code_clean = code.replace('-', '')
    print(f"Code Length (no dashes): {len(code_clean)}")
    
    # Step 3: Validate the code
    print("\n" + "=" * 60)
    print("STEP 3: Validate Activation Code")
    print("=" * 60)
    result = lm.validate_activation_code(code, master_key)
    print(f"Validation Result: {result}")
    
    # Step 4: Show internal validation logic
    print("\n" + "=" * 60)
    print("STEP 4: Internal Validation Logic")
    print("=" * 60)
    current_fp = lm.get_hardware_fingerprint()
    expected = lm.generate_activation_code(current_fp, master_key)
    
    input_clean = code.replace('-', '').replace(' ', '').upper()
    expected_clean = expected.replace('-', '').replace(' ', '').upper()
    
    print(f"Input Code (clean):    {input_clean}")
    print(f"Expected Code (clean): {expected_clean}")
    print(f"Codes Match: {input_clean == expected_clean}")
    
    # Step 5: Test with wrong key
    print("\n" + "=" * 60)
    print("STEP 5: Test with Wrong Master Key")
    print("=" * 60)
    wrong_result = lm.validate_activation_code(code, "WRONGKEY")
    print(f"Validation with wrong key: {wrong_result}")

if __name__ == "__main__":
    main()
