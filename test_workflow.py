"""
Simulate the actual workflow: Generate license, then try to activate
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.license_manager import LicenseManager

def simulate_workflow():
    lm = LicenseManager()
    
    # SCENARIO: Developer runs license generator
    print("SCENARIO 1: Developer runs license generator on customer's machine")
    print("=" * 70)
    
    fingerprint = lm.get_hardware_fingerprint()
    master_key = "CUSTOMER_ABC_2024"
    customer_name = "ABC Corporation"
    
    print(f"Customer: {customer_name}")
    print(f"Hardware Fingerprint: {fingerprint}")
    print(f"Master Key: {master_key}")
    
    # Generate activation code
    activation_code = lm.generate_activation_code(fingerprint, master_key)
    print(f"Generated Activation Code: {activation_code}")
    
    # The license generator SAVES the license automatically (THIS IS THE ISSUE!)
    print("\nLicense generator saves license automatically...")
    save_result = lm.save_license(activation_code, master_key, customer_name, 180)
    print(f"License saved: {save_result}")
    
    print("\n" + "=" * 70)
    print("SCENARIO 2: Customer tries to activate using the UI")
    print("=" * 70)
    
    # Customer enters the activation code in the UI
    print(f"\nCustomer enters:")
    print(f"  Customer Name: {customer_name}")
    print(f"  Master Key: {master_key}")
    print(f"  Activation Code: {activation_code}")
    
    # UI calls validate_activation_code
    print("\nUI validates activation code...")
    is_valid = lm.validate_activation_code(activation_code, master_key)
    print(f"Validation result: {is_valid}")
    
    if is_valid:
        print("\nSUCCESS: Activation code is valid!")
    else:
        print("\nFAILURE: Activation code is INVALID!")
        print("\nDebugging why it failed...")
        
        current_fp = lm.get_hardware_fingerprint()
        expected_code = lm.generate_activation_code(current_fp, master_key)
        
        print(f"  Current fingerprint: {current_fp}")
        print(f"  Original fingerprint: {fingerprint}")
        print(f"  Fingerprints match: {current_fp == fingerprint}")
        
        input_clean = activation_code.replace('-', '').replace(' ', '').upper()
        expected_clean = expected_code.replace('-', '').replace(' ', '').upper()
        
        print(f"  Input code (clean): {input_clean}")
        print(f"  Expected code (clean): {expected_clean}")
        print(f"  Codes match: {input_clean == expected_clean}")
    
    # Clean up
    print("\n" + "=" * 70)
    print("Cleaning up test license file...")
    lm.revoke_license()
    print("Done!")

if __name__ == "__main__":
    simulate_workflow()
