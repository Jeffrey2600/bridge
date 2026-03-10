"""
Debug script to test license activation logic
"""
from utils.license_manager import LicenseManager

def test_license_flow():
    lm = LicenseManager()
    
    # Get hardware fingerprint
    fingerprint = lm.get_hardware_fingerprint()
    print(f"Hardware Fingerprint: {fingerprint}")
    print(f"Length: {len(fingerprint)}")
    print()
    
    # Test with a master key
    master_key = "TEST_KEY_2024"
    print(f"Master Key: {master_key}")
    print()
    
    # Generate activation code
    activation_code = lm.generate_activation_code(fingerprint, master_key)
    print(f"Generated Activation Code: {activation_code}")
    print(f"Length (with dashes): {len(activation_code)}")
    print(f"Length (without dashes): {len(activation_code.replace('-', ''))}")
    print()
    
    # Test validation
    print("Testing validation...")
    is_valid = lm.validate_activation_code(activation_code, master_key)
    print(f"Validation Result: {is_valid}")
    print()
    
    # Test with wrong master key
    print("Testing with wrong master key...")
    is_valid_wrong = lm.validate_activation_code(activation_code, "WRONG_KEY")
    print(f"Validation Result (wrong key): {is_valid_wrong}")
    print()
    
    # Show what happens during validation
    print("=== Debugging Validation Process ===")
    current_fp = lm.get_hardware_fingerprint()
    expected_code = lm.generate_activation_code(current_fp, master_key)
    
    code_clean = activation_code.replace('-', '').replace(' ', '').upper()
    expected_clean = expected_code.replace('-', '').replace(' ', '').upper()
    
    print(f"Current Fingerprint: {current_fp}")
    print(f"Expected Code: {expected_code}")
    print(f"Input Code (cleaned): {code_clean}")
    print(f"Expected Code (cleaned): {expected_clean}")
    print(f"Match: {code_clean == expected_clean}")

if __name__ == "__main__":
    test_license_flow()
