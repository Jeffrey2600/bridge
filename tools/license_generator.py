"""
License Generator Tool
This tool is for the DEVELOPER to generate activation codes for customers.
Run this on the customer's computer to get their hardware fingerprint,
then generate the activation code using the customer's master key.

Usage:
    python tools/license_generator.py
"""
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.license_manager import LicenseManager
from datetime import datetime


def generate_license():
    """Generate license activation code for a customer"""
    print("=" * 70)
    print("WEIGHBRIDGE SYSTEM - LICENSE GENERATOR")
    print("=" * 70)
    print("\nThis tool generates activation codes for customers.")
    print("Run this on the customer's computer.\n")
    
    manager = LicenseManager()
    
    # Get hardware fingerprint
    print("Step 1: Collecting hardware fingerprint...")
    fingerprint = manager.get_hardware_fingerprint()
    print(f"Hardware Fingerprint: {fingerprint}\n")
    
    # Get customer information
    print("Step 2: Enter customer information")
    customer_name = input("Customer Name: ").strip()
    if not customer_name:
        print("Error: Customer name is required!")
        return
    
    # Get master key
    print("\nStep 3: Enter Master Key")
    print("(This is a unique key you assign to each customer)")
    master_key = input("Master Key: ").strip()
    if not master_key:
        print("Error: Master key is required!")
        return
    
    # Get validity period
    print("\nStep 4: License Validity Period")
    print("(Default: 180 days / 6 months)")
    validity_input = input("Enter validity in days (press Enter for 180 days): ").strip()
    try:
        validity_days = int(validity_input) if validity_input else 180
    except ValueError:
        validity_days = 180
    
    # Generate activation code
    print("\nStep 5: Generating activation code...")
    activation_code = manager.generate_activation_code(fingerprint, master_key)
    
    # Calculate expiry date
    expiry_date = datetime.now() + __import__('datetime').timedelta(days=validity_days)
    
    # Save license
    print("\nStep 6: Saving license...")
    if manager.save_license(activation_code, master_key, customer_name, validity_days):
        print("✓ License saved successfully!\n")
    else:
        print("✗ Error saving license!\n")
        return
    
    # Display license information
    print("=" * 70)
    print("LICENSE GENERATED SUCCESSFULLY")
    print("=" * 70)
    print(f"\nCustomer Name: {customer_name}")
    print(f"Hardware Fingerprint: {fingerprint}")
    print(f"Master Key: {master_key}")
    print(f"Activation Code: {activation_code}")
    print(f"Validity Period: {validity_days} days")
    print(f"Expiry Date: {expiry_date.strftime('%Y-%m-%d %H:%M:%S')}")
    print("\n" + "=" * 70)
    print("IMPORTANT: Save this information for your records!")
    print("=" * 70)
    print("\nActivation Code (for customer):")
    print(f"  {activation_code}")
    print("\n" + "-" * 70)
    print("\nCopy the activation code above and give it to the customer.")
    print("The customer should enter this code in the License Activation dialog.")
    print("\nNote: This activation code is ONE-TIME USE and tied to this computer.")
    print("If the customer tries to use it on another computer, it will NOT work.")
    print("\n" + "=" * 70)


def generate_remote_license():
    """Generate license using a fingerprint sent by the customer"""
    print("=" * 70)
    print("REMOTE LICENSE GENERATOR")
    print("=" * 70)
    print("\nUse this when the customer sends you their Hardware Fingerprint.")
    
    manager = LicenseManager()
    
    # Step 1: Input Fingerprint
    print("\nStep 1: Enter Customer's Hardware Fingerprint")
    fingerprint = input("Fingerprint: ").strip()
    if not fingerprint:
        print("Error: Fingerprint is required!")
        return
        
    # Get customer information
    print("\nStep 2: Enter customer information")
    customer_name = input("Customer Name: ").strip()
    if not customer_name:
        print("Error: Customer name is required!")
        return
    
    # Get master key
    print("\nStep 3: Enter Master Key")
    print("(This is a unique key you assign to each customer)")
    master_key = input("Master Key: ").strip()
    if not master_key:
        print("Error: Master key is required!")
        return
    
    # Get validity period
    print("\nStep 4: License Validity Period")
    print("(Default: 180 days / 6 months)")
    validity_input = input("Enter validity in days (press Enter for 180 days): ").strip()
    try:
        validity_days = int(validity_input) if validity_input else 180
    except ValueError:
        validity_days = 180
    
    # Generate activation code
    print("\nStep 5: Generating activation code...")
    activation_code = manager.generate_activation_code(fingerprint, master_key)
    
    # Calculate expiry date
    expiry_date = datetime.now() + __import__('datetime').timedelta(days=validity_days)
    
    # Display license information
    print("=" * 70)
    print("LICENSE GENERATED SUCCESSFULLY")
    print("=" * 70)
    print(f"\nCustomer Name: {customer_name}")
    print(f"Hardware Fingerprint: {fingerprint}")
    print(f"Master Key: {master_key}")
    print(f"Activation Code: {activation_code}")
    print(f"Validity Period: {validity_days} days")
    print(f"Expiry Date: {expiry_date.strftime('%Y-%m-%d %H:%M:%S')}")
    print("\n" + "=" * 70)
    print("IMPORTANT: Save this information for your records!")
    print("=" * 70)
    print("\nActivation Code (for customer):")
    print(f"  {activation_code}")
    print("\n" + "-" * 70)
    print("\nSend this Activation Code (and Master Key) to the Customer.")
    print("\n" + "=" * 70)


def get_fingerprint_only():
    """Quick function to get hardware fingerprint only"""
    manager = LicenseManager()
    fingerprint = manager.get_hardware_fingerprint()
    print(f"\nHardware Fingerprint: {fingerprint}\n")
    print("You can use this fingerprint to generate activation codes remotely")
    print("if you have the license generator script that accepts fingerprint input.")


if __name__ == "__main__":
    try:
        print("\nLicense Generator Menu:")
        print("1. Generate Full License (Run on Customer PC)")
        print("2. Generate License from Remote Fingerprint (Run on Developer PC)")
        print("3. Get Hardware Fingerprint Only")
        choice = input("\nSelect option (1-3): ").strip()
        
        if choice == "1":
            generate_license()
        elif choice == "2":
            generate_remote_license()
        elif choice == "3":
            get_fingerprint_only()
        else:
            print("Invalid choice!")
            
    except KeyboardInterrupt:
        print("\n\nOperation cancelled.")
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
