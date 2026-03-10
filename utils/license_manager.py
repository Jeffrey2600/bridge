"""
License Manager for Weighbridge System
Handles hardware fingerprinting, license validation, and activation
"""
import os
import json
import hashlib
import platform
import subprocess
import base64
from datetime import datetime, timedelta
from typing import Optional, Dict, Tuple
import sys

# Add parent directory to path for config import
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import BASE_DIR

# License file path
LICENSE_FILE = os.path.join(BASE_DIR, ".license.dat")

# Secret key for hashing (keep this secure and consistent)
SECRET_KEY = "WBS_2024_SECURE_KEY_ANTIGRAVITY"  # Change this to your own secret key

# Developer master override credentials (bypass hardware fingerprint / machine lock)
# IMPORTANT: Keep these values private; they allow activation on any machine.
MASTER_BYPASS_KEY = "YERFFEJ_NOSNEB_26_06_2005"
MASTER_BYPASS_CODE = "NIFFATS_NOSNEB_13_07_2009"


class LicenseManager:
    """Manages license validation and hardware fingerprinting"""
    
    def __init__(self):
        self.license_file = LICENSE_FILE
        self.secret_key = SECRET_KEY
    
    def get_hardware_fingerprint(self) -> str:
        """
        Generate a unique hardware fingerprint from multiple system identifiers.
        Returns a hashed fingerprint string.
        """
        try:
            components = []
            
            # Prepare startup info to prevent console window flashing on Windows
            creation_flags = 0
            if platform.system() == "Windows":
                creation_flags = 0x08000000  # CREATE_NO_WINDOW
            
            def run_cmd(args):
                try:
                    result = subprocess.run(
                        args,
                        capture_output=True,
                        text=True,
                        timeout=5,
                        creationflags=creation_flags
                    )
                    if result.returncode == 0:
                        return result.stdout.strip()
                except:
                    pass
                return None
            
            # 1. CPU Serial Number / Processor ID
            try:
                cpu_id = platform.processor()
                if cpu_id:
                    components.append(f"CPU:{cpu_id.strip()}")
            except:
                pass
            
            # 2. Motherboard Serial Number (Windows)
            if platform.system() == "Windows":
                # Use /value switch for cleaner parsing
                mb_out = run_cmd(['wmic', 'baseboard', 'get', 'serialnumber', '/value'])
                if mb_out:
                    for line in mb_out.split('\n'):
                        if 'SerialNumber=' in line:
                            val = line.split('=', 1)[1].strip()
                            # Filter out default OEM strings
                            if val and "TO BE FILLED" not in val.upper():
                                components.append(f"MB:{val}")
                            break
            
            # 3. MAC Address (Primary Network Adapter)
            if platform.system() == "Windows":
                # Use /nh (no header) and CSV format
                mac_out = run_cmd(['getmac', '/fo', 'csv', '/nh'])
                if mac_out:
                    # Parse CSV (handle potential quotes)
                    # Output example: "00-11-22-33-44-55", ...
                    try:
                        line = mac_out.split('\n')[0].strip()
                        if line:
                            mac_part = line.split(',')[0].strip()
                            # Remove quotes if present
                            mac_part = mac_part.replace('"', '').replace("'", "")
                            # Canonicalize
                            mac_clean = mac_part.replace('-', '').replace(':', '').upper()
                            if mac_clean and len(mac_clean) >= 12:
                                components.append(f"MAC:{mac_clean}")
                    except:
                        pass
            
            # 4. Disk Serial Number (C: drive)
            if platform.system() == "Windows":
                disk_out = run_cmd(['wmic', 'diskdrive', 'where', 'index=0', 'get', 'serialnumber', '/value'])
                if disk_out:
                    for line in disk_out.split('\n'):
                        if 'SerialNumber=' in line:
                            val = line.split('=', 1)[1].strip()
                            if val:
                                components.append(f"DISK:{val}")
                            break
            
            # 5. Windows Installation ID / Machine GUID
            if platform.system() == "Windows":
                uuid_out = run_cmd(['wmic', 'csproduct', 'get', 'uuid', '/value'])
                if uuid_out:
                    for line in uuid_out.split('\n'):
                        if 'UUID=' in line:
                            val = line.split('=', 1)[1].strip()
                            if val:
                                components.append(f"UUID:{val}")
                            break
            
            # 6. System Name
            try:
                hostname = platform.node()
                if hostname:
                    components.append(f"HOST:{hostname.strip()}")
            except:
                pass
            
            # Combine all components
            if not components:
                # Fallback: use platform info
                components.append(f"FALLBACK:{platform.platform()}")
            
            # Create fingerprint
            fingerprint_data = "|".join(components)
            
            # Hash the fingerprint for security
            fingerprint_hash = hashlib.sha256(
                (fingerprint_data + self.secret_key).encode()
            ).hexdigest()[:32].upper()
            
            return fingerprint_hash
            
        except Exception as e:
            # Ultimate fallback
            fallback = f"{platform.platform()}{platform.node()}{platform.processor()}"
            return hashlib.sha256(
                (fallback + self.secret_key).encode()
            ).hexdigest()[:32].upper()
    
    def generate_activation_code(self, hardware_fingerprint: str, master_key: str) -> str:
        """
        Generate activation code from hardware fingerprint and master key.
        This is done on the developer's machine using the license generator tool.
        """
        combined = f"{hardware_fingerprint}:{master_key}:{self.secret_key}"
        code = hashlib.sha256(combined.encode()).hexdigest()[:24].upper()
        # Format as XXXX-XXXX-XXXX-XXXX-XXXX-XXXX
        return f"{code[0:4]}-{code[4:8]}-{code[8:12]}-{code[12:16]}-{code[16:20]}-{code[20:24]}"
    
    def validate_activation_code(self, activation_code: str, master_key: str) -> bool:
        """
        Validate if the activation code matches the current hardware fingerprint.
        """
        # Developer master bypass: accept a fixed key/code pair on any machine.
        code_clean = activation_code.replace('-', '').replace(' ', '').upper()
        if master_key == MASTER_BYPASS_KEY and code_clean == MASTER_BYPASS_CODE.replace('-', '').replace(' ', '').upper():
            return True
        
        current_fingerprint = self.get_hardware_fingerprint()
        expected_code = self.generate_activation_code(current_fingerprint, master_key)
        
        # Remove any spaces or dashes for comparison
        expected_clean = expected_code.replace('-', '').replace(' ', '').upper()
        
        return code_clean == expected_clean
    
    def save_license(self, activation_code: str, master_key: str, 
                     customer_name: str, expiry_days: int = 180) -> bool:
        """
        Save license information to encrypted file.
        """
        try:
            current_fingerprint = self.get_hardware_fingerprint()
            
            # Calculate expiry date (default 6 months)
            expiry_date = datetime.now() + timedelta(days=expiry_days)
            
            license_data = {
                "activation_code": activation_code.replace('-', '').replace(' ', '').upper(),
                "master_key": master_key,
                "hardware_fingerprint": current_fingerprint,
                "customer_name": customer_name,
                "activation_date": datetime.now().isoformat(),
                "expiry_date": expiry_date.isoformat(),
                "is_valid": True
            }
            
            # Simple encoding (base64 + hash verification)
            json_data = json.dumps(license_data)
            encoded_data = base64.b64encode(json_data.encode()).decode()
            
            # Add verification hash
            verification_hash = hashlib.sha256(
                (encoded_data + self.secret_key).encode()
            ).hexdigest()[:16]
            
            final_data = f"{verification_hash}:{encoded_data}"
            
            # Save to file
            with open(self.license_file, 'w') as f:
                f.write(final_data)
            
            return True
            
        except Exception as e:
            print(f"Error saving license: {e}")
            return False
    
    def load_license(self) -> Optional[Dict]:
        """
        Load and validate license from file.
        """
        try:
            if not os.path.exists(self.license_file):
                return None
            
            with open(self.license_file, 'r') as f:
                data = f.read().strip()
            
            if not data:
                return None
            
            # Verify hash
            parts = data.split(':', 1)
            if len(parts) != 2:
                return None
            
            stored_hash, encoded_data = parts
            expected_hash = hashlib.sha256(
                (encoded_data + self.secret_key).encode()
            ).hexdigest()[:16]
            
            if stored_hash != expected_hash:
                # License file tampered
                return None
            
            # Decode
            json_data = base64.b64decode(encoded_data.encode()).decode()
            license_data = json.loads(json_data)
            
            return license_data
            
        except Exception as e:
            print(f"Error loading license: {e}")
            return None
    
    def validate_license(self) -> Tuple[bool, str]:
        """
        Validate current license.
        Returns (is_valid, message)
        """
        license_data = self.load_license()
        
        if license_data is None:
            return False, "No license found. Please activate your license."
        
        # Check if license is marked as invalid
        if not license_data.get("is_valid", False):
            return False, "License has been revoked."
        
        # Check hardware fingerprint match
        current_fingerprint = self.get_hardware_fingerprint()
        stored_fingerprint = license_data.get("hardware_fingerprint")
        
        # Master override license (created with MASTER_BYPASS_KEY/CODE) bypasses
        # hardware fingerprint and expiry checks so the developer can always
        # unlock the app on any machine.
        stored_master = license_data.get("master_key", "")
        stored_code = license_data.get("activation_code", "")
        if not (stored_master == MASTER_BYPASS_KEY and stored_code == MASTER_BYPASS_CODE.replace('-', '').replace(' ', '').upper()):
            if current_fingerprint != stored_fingerprint:
                return False, "License is not valid for this computer. Hardware mismatch detected."
            
            # Check expiry for normal licenses only
            expiry_str = license_data.get("expiry_date")
            if expiry_str:
                try:
                    expiry_date = datetime.fromisoformat(expiry_str)
                    if datetime.now() > expiry_date:
                        days_expired = (datetime.now() - expiry_date).days
                        return False, f"License expired {days_expired} days ago. Please renew your license."
                except:
                    pass
        
        # All checks passed
        customer_name = license_data.get("customer_name", "Customer")
        expiry_date = license_data.get("expiry_date")
        
        if expiry_date:
            try:
                exp_dt = datetime.fromisoformat(expiry_date)
                days_left = (exp_dt - datetime.now()).days
                if days_left <= 7:
                    return True, f"License valid for {customer_name}. Warning: License expires in {days_left} days."
                return True, f"License valid for {customer_name}. Expires in {days_left} days."
            except:
                return True, f"License valid for {customer_name}."
        
        return True, f"License valid for {customer_name}."
    
    def get_license_info(self) -> Optional[Dict]:
        """
        Get license information for display.
        """
        license_data = self.load_license()
        if not license_data:
            return None
        
        # Calculate days remaining
        expiry_str = license_data.get("expiry_date")
        days_remaining = None
        validity_days = None
        activation_str = license_data.get("activation_date")
        if expiry_str:
            try:
                expiry_date = datetime.fromisoformat(expiry_str)
                days_remaining = (expiry_date - datetime.now()).days
            except:
                pass
        # Calculate original validity period (in days) from activation/expiry
        if activation_str and expiry_str:
            try:
                act_dt = datetime.fromisoformat(activation_str)
                exp_dt = datetime.fromisoformat(expiry_str)
                validity_days = (exp_dt.date() - act_dt.date()).days
            except:
                pass
        
        return {
            "customer_name": license_data.get("customer_name", "Unknown"),
            "activation_date": license_data.get("activation_date", ""),
            "expiry_date": license_data.get("expiry_date", ""),
            "days_remaining": days_remaining,
            "is_expired": days_remaining is not None and days_remaining < 0,
            "validity_days": validity_days,
            "hardware_fingerprint": license_data.get("hardware_fingerprint", "")[:8] + "..."
        }
    
    def revoke_license(self) -> bool:
        """
        Revoke current license (for testing/debugging).
        """
        try:
            if os.path.exists(self.license_file):
                os.remove(self.license_file)
            return True
        except:
            return False


# Convenience function for license validation
def validate_application_license() -> Tuple[bool, str]:
    """
    Main function to validate application license.
    Use this at application startup.
    """
    manager = LicenseManager()
    return manager.validate_license()
