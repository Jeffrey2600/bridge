# Developer's License Generation Guide

## Quick Start

### For You (Developer) - Generating Licenses for Customers

#### Method 1: Using Batch File (Windows - Easiest)
1. Double-click `tools\generate_license.bat`
2. Follow the on-screen prompts

#### Method 2: Using Command Line
1. Open Command Prompt or PowerShell in the project folder
2. Run: `python tools\license_generator.py`
3. Follow the on-screen prompts

#### Method 3: Remote Generation (No Python on Customer PC)
1. Ask Customer to open the App > Settings > Activate License
2. Ask them to copy and send you the **Hardware Fingerprint**
3. Run `python tools\license_generator.py` on **YOUR** PC
4. Select Option 2: "Generate License from Remote Fingerprint"
5. Enter the fingerprint and generate the code.

---

## Step-by-Step Process

### Step 1: Go to Customer's Computer
- **IMPORTANT**: You MUST run the license generator on the **customer's computer**
- The activation code is tied to that specific computer's hardware

### Step 2: Run License Generator
```bash
python tools\license_generator.py
```

### Step 3: Enter Customer Information

The tool will ask for:

1. **Customer Name**
   - Example: "ABC Corporation", "XYZ Limited"
   - This will be displayed in the application

2. **Master Key**
   - **This is YOUR secret key** - assign one per customer
   - Format suggestion: `CUSTOMERNAME_YYYY` or `CUSTOMERID_MASTER`
   - Examples:
     - `ABC_CORP_2024`
     - `XYZ_LTD_MASTER`
     - `CUSTOMER001_2024`
   - **Keep this in your records!** You'll need it for renewals

3. **Validity Period** (days)
   - Default: 180 days (6 months)
   - Press Enter for default, or enter custom number of days

### Step 4: Save the Information

The tool will display:
- **Hardware Fingerprint**: Unique ID for this computer
- **Activation Code**: Format like `ABCD-EFGH-IJKL-MNOP-QRST-UVWX`
- **Expiry Date**: When the license expires

**SAVE THIS INFORMATION** in your records:
- Customer Name
- Master Key
- Activation Code
- Hardware Fingerprint
- Activation Date
- Expiry Date

### Step 5: Give to Customer

Give the customer:
- ✅ **Activation Code** (the formatted code)
- ✅ **Master Key** (they need this to activate)

**DO NOT** give them:
- ❌ Hardware Fingerprint (for your records only)
- ❌ License file

---

## Master Key Management

### Why Master Keys?
- Each customer gets a unique master key
- Master keys help you track and manage licenses
- If a customer reports issues, you can verify their master key
- Master keys ensure only YOU can generate activation codes

### Best Practices:
1. **Use a consistent format**: `CUSTOMERNAME_YYYY` or `CUSTOMERID_MASTER`
2. **Store in a database/spreadsheet**:
   - Customer Name
   - Master Key
   - Activation Code
   - Hardware Fingerprint
   - Computer Details
   - Activation Date
   - Expiry Date
3. **Keep master keys secure** - they're your control mechanism
4. **One master key per customer** - don't reuse

### Example Master Key Database:
```
Customer Name    | Master Key           | Activation Code    | Expiry Date
-----------------|---------------------|-------------------|-------------
ABC Corporation  | ABC_CORP_2024       | ABCD-EFGH-...     | 2024-06-07
XYZ Limited      | XYZ_LTD_2024        | WXYZ-ABCD-...     | 2024-07-15
Customer 001     | CUST001_2024        | EFGH-IJKL-...     | 2024-08-20
```

---

## License Renewal Process

### When a License is About to Expire

1. **Generate a NEW activation code**:
   - Use the **SAME master key** (or new one if preferred)
   - Run on the **SAME computer** (customer's computer)
   - Use `tools\license_generator.py`

2. **Give customer the new activation code**

3. **Customer activates**:
   - Go to Settings → License Information
   - Click "Activate / Change License"
   - Enter new activation code

4. **Old activation code becomes invalid** - this is by design!

---

## Troubleshooting

### Customer Says "License Not Valid for This Computer"
- **Problem**: They're trying to use the activation code on a different computer
- **Solution**: Each activation code works only on ONE computer. Generate a new code on their actual computer.

### Customer Says "License Expired"
- **Problem**: Their 6-month period ended
- **Solution**: Generate a renewal license using the same process

### Customer's Computer Hardware Changed
- **Problem**: Hardware fingerprint changed (new motherboard/CPU)
- **Solution**: Generate a new activation code on the new hardware

### Activation Code Doesn't Work
- Check: Master key is correct
- Check: Activation code format is correct (XXXX-XXXX-XXXX-XXXX-XXXX-XXXX)
- Check: Code hasn't been used on another computer
- Check: Generated on the same computer

---

## Security Notes

### How It Works:
1. **Hardware Fingerprinting**: Combines multiple hardware IDs (CPU, motherboard, MAC, disk, etc.)
2. **Activation Code Generation**: Hash of hardware fingerprint + master key + secret key
3. **One-Time Use**: Each activation code can only be used once
4. **Hardware Binding**: License is tied to specific computer hardware
5. **Tamper Detection**: License file is encrypted and hashed

### What This Prevents:
- ✅ Copying the application to another computer (license won't work)
- ✅ Sharing activation codes (each code works only on one computer)
- ✅ Using old activation codes after renewal (old codes become invalid)
- ✅ Tampering with license file (integrity check fails)

---

## File Locations

```
Project/
├── tools/
│   ├── license_generator.py        # Main license generator tool
│   └── generate_license.bat        # Windows batch file (easier to run)
├── utils/
│   └── license_manager.py          # Core licensing logic
├── ui/
│   └── license_activation_dialog.py # Customer activation UI
└── .license.dat                     # License file (created after activation, customer's computer)
```

---

## Quick Reference

### Generate License:
```bash
python tools\license_generator.py
```

### What Customer Needs:
- Activation Code
- Master Key

### What You Keep:
- Master Key
- Hardware Fingerprint
- Activation Code (for records)
- All license details

---

## Support

If you encounter issues:
1. Check hardware fingerprint matches customer's computer
2. Verify master key is correct
3. Ensure activation code format is correct
4. Check that code hasn't been used on another computer
5. Verify you're running on the customer's actual computer

---

**Last Updated**: 2024-12-07
