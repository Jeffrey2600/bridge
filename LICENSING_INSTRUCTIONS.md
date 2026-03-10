# Weighbridge System - Licensing System Instructions

## Overview

This application includes a secure offline licensing system that:
- Ties each installation to a specific computer (hardware fingerprinting)
- Requires activation codes that are one-time use
- Prevents unauthorized distribution
- Supports 6-month license periods with renewal system

---

## For the Developer (You)

### How to Generate Licenses for Customers

#### Step 1: Run the License Generator Tool

**On the Customer's Computer:**

1. Navigate to the application folder
2. Open Command Prompt or PowerShell in that folder
3. Run the license generator:
   ```bash
   python tools/license_generator.py
   ```

   **OR** if you have the executable:
   ```bash
   WeighbridgeSystem.exe --generate-license
   ```
   (Note: You may need to create a separate batch file for this)

#### Step 2: Enter Customer Information

The tool will prompt you for:
- **Customer Name**: The name of the customer/company
- **Master Key**: A unique key you assign to each customer (keep this secret!)
  - Example: `CUSTOMER001_2024`, `ABC_CORP_MASTER`, etc.
  - Use a consistent format for tracking
  - Store this master key in your records
- **Validity Period**: Number of days (default: 180 days = 6 months)

#### Step 3: Get the Activation Code

The tool will generate:
- **Hardware Fingerprint**: Unique ID for this computer
- **Activation Code**: Code in format `XXXX-XXXX-XXXX-XXXX-XXXX-XXXX`

**Important**: Save this information in your records!

#### Step 4: Give Activation Code to Customer

Give the customer:
- **Activation Code** (the formatted code like `ABCD-EFGH-IJKL-MNOP-QRST-UVWX`)
- **Master Key** (they need this to activate)

**DO NOT** give them the hardware fingerprint or license file.

---

### Master Key Management

**Why Master Keys?**
- Each customer gets a unique master key
- Master keys help you track and manage licenses
- If a customer reports issues, you can verify their master key

**Best Practices:**
- Use format: `CUSTOMERNAME_YYYY` or `CUSTOMERID_MASTER`
- Store master keys in a secure database/spreadsheet
- Keep records of:
  - Customer Name
  - Master Key
  - Activation Code
  - Hardware Fingerprint
  - Activation Date
  - Expiry Date
  - Computer Details (for support)

**Example Master Keys:**
```
ABC_CORP_2024
XYZ_LTD_MASTER
CUSTOMER001_2024
```

---

### License Renewal Process

When a customer's license is about to expire (6 months):

1. **Contact the customer** (they'll also see warnings in the app)
2. **Generate a NEW activation code** using the same process
   - Use the SAME master key (or a new one if preferred)
   - Generate on the SAME computer (same hardware fingerprint)
3. **Customer activates** using the new code in the License Activation dialog

**Important**: The old activation code becomes invalid once a new one is activated.

---

### Troubleshooting for Customers

**Customer says "License not valid for this computer":**
- They're trying to use the activation code on a different computer
- Each activation code is tied to one specific computer
- Solution: Generate a new activation code on their actual computer

**Customer says "License expired":**
- Their 6-month period has ended
- Solution: Generate a renewal license (same process, new code)

**Customer's computer hardware changed:**
- If they changed motherboard/CPU significantly, hardware fingerprint changes
- Solution: Generate a new activation code on the new hardware

---

## For Your Customers

### How to Activate the Application

1. **Launch the Application**
   - If no license is found, you'll see the License Activation dialog automatically
   - If license exists, go to **Settings** → **License Information** → Click **"Activate / Change License"**

2. **Enter Information**
   - **Customer Name**: Your company/name
   - **Master Key**: The master key provided by your vendor
   - **Activation Code**: The activation code provided by your vendor (format: `XXXX-XXXX-XXXX-XXXX-XXXX-XXXX`)

3. **Click "Activate License"**
   - The system will validate the code
   - If successful, license is activated for 6 months
   - The code is now locked to this computer

### License Information

To view your license details:
- Go to **Settings** → **License Information**
- You'll see:
  - Customer Name
  - Activation Date
  - Expiry Date
  - Days Remaining
  - Status

### License Renewal

**Before Expiry:**
- You'll see warnings when license has 7 days or less remaining
- Contact your vendor for renewal before expiry

**After Expiry:**
- Application will still run (grace period)
- You'll see expiration warnings
- Contact your vendor for renewal immediately

**To Renew:**
1. Contact your vendor
2. Provide your master key (if requested)
3. Receive new activation code
4. Go to Settings → License Information → Activate / Change License
5. Enter the new activation code

---

## Technical Details

### Hardware Fingerprinting

The system uses multiple hardware identifiers:
- CPU Processor ID
- Motherboard Serial Number
- MAC Address (Primary Network Adapter)
- Disk Serial Number
- Windows Installation UUID
- Computer Hostname

All identifiers are combined and hashed to create a unique fingerprint.

### License File Storage

- **Location**: `.license.dat` in the application directory
- **Format**: Encrypted JSON (base64 encoded with verification hash)
- **Security**: 
  - License is tied to hardware fingerprint
  - File is tamper-proof (hash verification)
  - Activation codes are one-time use

### Security Features

1. **Hardware Binding**: License only works on the computer it was activated on
2. **One-Time Codes**: Each activation code can only be used once
3. **Encrypted Storage**: License data is encoded and hashed
4. **Tamper Detection**: License file integrity is checked
5. **Expiration Tracking**: Automatic expiry date validation

---

## FAQ

**Q: Can I move the application to another computer?**
A: No, the license is tied to the specific computer. Contact your vendor for a new activation code for the new computer.

**Q: What if my computer hardware changes?**
A: Minor changes (RAM, hard drive) won't affect the license. Major changes (motherboard, CPU) may require a new activation code.

**Q: Can I use the same activation code on multiple computers?**
A: No, each activation code works only on one computer. Each computer needs its own activation code.

**Q: What happens if I lose my activation code?**
A: Contact your vendor. They can generate a new one using your master key and hardware fingerprint.

**Q: How do I know when my license expires?**
A: Check Settings → License Information. You'll also see warnings when 7 days or less remain.

**Q: Can the vendor revoke my license?**
A: Technically yes, but in normal operation, licenses are valid until expiry. Renewal is done by generating a new activation code.

---

## File Structure

```
weighbridge/
├── utils/
│   └── license_manager.py          # Core licensing logic
├── ui/
│   └── license_activation_dialog.py # Activation UI
├── tools/
│   └── license_generator.py        # License generator tool (for you)
├── main.py                          # Main app (checks license on startup)
└── .license.dat                     # License file (created after activation)
```

---

## Support

If you encounter issues with licensing:
1. Check the hardware fingerprint matches
2. Verify the activation code format
3. Ensure master key is correct
4. Contact support with:
   - Customer name
   - Master key (if you're the customer)
   - Hardware fingerprint
   - Error message

---

**Last Updated**: 2024-12-07
**Version**: 1.0
