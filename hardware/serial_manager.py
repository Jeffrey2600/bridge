import serial
import serial.tools.list_ports
from PyQt6.QtCore import QThread, pyqtSignal, QMutex, QWaitCondition

class SerialManager(QThread):
    weight_received = pyqtSignal(float, bool) # weight, is_stable
    error_occurred = pyqtSignal(str)
    connection_status = pyqtSignal(bool)
    raw_data_received = pyqtSignal(str)  # For debugging

    def __init__(self):
        super().__init__()
        self.port = None
        self.baud_rate = 2400
        self.parity = serial.PARITY_EVEN
        self.stop_bits = serial.STOPBITS_ONE
        self.bytesize = serial.SEVENBITS
        self.timeout = 0.1  # Short timeout for non-blocking reads
        
        self.serial_conn = None
        self.is_running = False
        self.mutex = QMutex()
        self.cond = QWaitCondition()

    def set_settings(self, port, baud_rate, parity=serial.PARITY_NONE, stop_bits=serial.STOPBITS_ONE, bytesize=serial.EIGHTBITS):
        self.port = port
        self.baud_rate = baud_rate
        self.parity = parity
        self.stop_bits = stop_bits
        self.bytesize = bytesize
        print(f"Serial settings updated: Port={port}, Baud={baud_rate}, Parity={parity}, DataBits={bytesize}, StopBits={stop_bits}")

    def run(self):
        self.is_running = True
        try:
            self.serial_conn = serial.Serial(
                port=self.port,
                baudrate=self.baud_rate,
                parity=self.parity,
                stopbits=self.stop_bits,
                bytesize=self.bytesize,
                timeout=self.timeout
            )
            # Flush any existing data in buffers
            self.serial_conn.reset_input_buffer()
            self.serial_conn.reset_output_buffer()
            parity_name = "EVEN" if self.parity == serial.PARITY_EVEN else "ODD" if self.parity == serial.PARITY_ODD else "NONE"
            data_bits_name = "7" if self.bytesize == serial.SEVENBITS else "8"
            print(f"✓ Serial connected successfully!")
            print(f"  Port: {self.port}")
            print(f"  Baud Rate: {self.baud_rate}")
            print(f"  Parity: {parity_name}")
            print(f"  Data Bits: {data_bits_name}")
            print(f"  Stop Bits: {self.stop_bits}")
            print(f"  Timeout: {self.timeout}s")
            print(f"  Waiting for data...")
            print(f"  Note: If indicator is in 'Request' mode, it may need a command to send data")
            self.connection_status.emit(True)
            
            # Small delay to let connection stabilize
            self.msleep(100)
        except serial.SerialException as e:
            error_msg = f"Failed to connect to {self.port}: {str(e)}"
            print(error_msg)
            self.error_occurred.emit(error_msg)
            self.connection_status.emit(False)
            return

        buffer = b""  # Buffer for incomplete data (bytes)
        last_processed = ""  # Track last processed to avoid duplicates
        no_data_count = 0  # Count consecutive polls with no data
        
        while self.is_running:
            try:
                # Try multiple methods to read data
                bytes_waiting = self.serial_conn.in_waiting
                raw_data = b""
                
                # Always try to read available data first
                if bytes_waiting > 0:
                    no_data_count = 0  # Reset counter when data arrives
                    print(f"✓ Data available: {bytes_waiting} bytes")
                    # Read all available data as bytes
                    raw_data = self.serial_conn.read(bytes_waiting)
                else:
                    # Try reading even if in_waiting says 0
                    # Some drivers don't report in_waiting correctly
                    try:
                        # Try a non-blocking read (will return immediately if no data)
                        test_read = self.serial_conn.read(1)
                        if test_read:
                            raw_data = test_read
                            # Read remaining bytes if any
                            remaining = self.serial_conn.in_waiting
                            if remaining > 0:
                                raw_data += self.serial_conn.read(remaining)
                            print(f"✓ Read via read(1): {len(raw_data)} bytes (in_waiting was 0)")
                    except:
                        pass
                    
                    # Also try readline as backup (with short timeout)
                    if not raw_data:
                        try:
                            # Temporarily set shorter timeout for readline
                            old_timeout = self.serial_conn.timeout
                            self.serial_conn.timeout = 0.05  # Very short timeout
                            line_data = self.serial_conn.readline()
                            self.serial_conn.timeout = old_timeout
                            if line_data:
                                raw_data = line_data
                                print(f"✓ Read via readline(): {len(raw_data)} bytes")
                        except:
                            pass
                
                # Process data if we have any
                if raw_data:
                    print(f"Read {len(raw_data)} bytes, hex: {raw_data.hex()}")
                    # Add to buffer
                    buffer += raw_data
                    
                    # Try to find complete messages
                    # Avery indicators often use CR/LF or specific terminators
                    # Try splitting by common terminators
                    terminators = [b'\r\n', b'\n', b'\r', b'\x03', b'\x0d\x0a']  # CRLF, LF, CR, ETX
                    
                    for terminator in terminators:
                        if terminator in buffer:
                            parts = buffer.split(terminator)
                            buffer = parts[-1]  # Keep incomplete part
                            
                            # Process complete messages
                            for part in parts[:-1]:
                                if part:  # Non-empty part
                                    try:
                                        # Try different encodings
                                        try:
                                            line = part.decode('utf-8').strip()
                                        except:
                                            try:
                                                line = part.decode('ascii', errors='ignore').strip()
                                            except:
                                                line = part.decode('latin-1', errors='ignore').strip()
                                        
                                        if line and line != last_processed:
                                            last_processed = line
                                            # Emit raw data for debugging
                                            self.raw_data_received.emit(line)
                                            
                                            # Parse weight from line
                                            weight = self.parse_weight(line)
                                            
                                            if weight is not None:
                                                # Check for stability indicators
                                                is_stable = ('ST' in line.upper() or 
                                                            'STABLE' in line.upper() or
                                                            'GS' in line.upper() or
                                                            'ST,GS' in line.upper())
                                                self.weight_received.emit(weight, is_stable)
                                            else:
                                                # Debug: show what we received
                                                print(f"DEBUG - Raw bytes: {part.hex()}")
                                                print(f"DEBUG - Decoded text: {repr(line)}")
                                                print(f"DEBUG - Could not parse weight from: {line}")
                                                # Still emit raw data so user can see it
                                                self.raw_data_received.emit(f"Unparsed: {line}")
                                    except Exception as decode_error:
                                        print(f"Decode error: {decode_error}, raw bytes: {part.hex()}")
                            
                            break  # Found terminator, processed messages
                    
                    # If buffer is getting large without terminator, process it anyway
                    # (some indicators send fixed-length packets)
                    # Also try processing smaller buffers for continuous data
                    if len(buffer) >= 10:  # Reduced threshold for faster processing
                        try:
                            # Try to decode what we have
                            try:
                                line = buffer.decode('utf-8', errors='ignore').strip()
                            except:
                                line = buffer.decode('ascii', errors='ignore').strip()
                            
                            if line and line != last_processed:
                                last_processed = line
                                self.raw_data_received.emit(line)
                                weight = self.parse_weight(line)
                                if weight is not None:
                                    is_stable = ('ST' in line.upper() or 
                                                'STABLE' in line.upper() or
                                                'GS' in line.upper())
                                    self.weight_received.emit(weight, is_stable)
                                buffer = b""  # Clear after processing
                        except:
                            # If can't decode, clear buffer to prevent overflow
                            if len(buffer) > 100:
                                buffer = b""
                else:
                    # No data available
                    no_data_count += 1
                    # Every 200 polls (10 seconds), log that we're waiting
                    if no_data_count % 200 == 0:
                        print(f"⏳ Waiting for data on {self.port}... (poll {no_data_count}, ~{no_data_count * 50 / 1000:.1f}s)")
                        # Check if port is still open
                        if not self.serial_conn.is_open:
                            print(f"⚠️  Serial port {self.port} is closed!")
                            break
                        
            except serial.SerialException as e:
                error_msg = f"Serial error: {str(e)}"
                print(error_msg)
                self.error_occurred.emit(error_msg)
                break
            except Exception as e:
                # Don't break on decode errors, just log and continue
                error_msg = f"Data parsing error: {str(e)}"
                print(error_msg)
                import traceback
                traceback.print_exc()
                self.error_occurred.emit(error_msg)
            
            self.msleep(50) # Reduced poll interval for faster response

        if self.serial_conn and self.serial_conn.is_open:
            self.serial_conn.close()
        self.connection_status.emit(False)

    def send_request_command(self, command=b'\r'):
        """Send a request command to the indicator (if in Request mode).
        Common commands: \\r (carriage return), \\n (newline), or specific protocol commands."""
        if self.serial_conn and self.serial_conn.is_open:
            try:
                self.serial_conn.write(command)
                self.serial_conn.flush()
                print(f"Sent request command: {command.hex()}")
                return True
            except Exception as e:
                print(f"Failed to send request command: {e}")
                return False
        return False
    
    def stop(self):
        self.is_running = False
        self.wait()

    def parse_weight(self, data_str):
        """
        Extracts weight value from the string.
        Handles various formats including Avery indicator formats:
        - "ST,GS,  +  1000kg"
        - "ST,GS,+001234.5"
        - "1000.50"
        - "+1000.5"
        - "WT:1000.5"
        - Fixed format with spaces: "ST GS +001234"
        """
        import re
        
        # Remove common units and whitespace
        cleaned = data_str.replace('kg', '').replace('KG', '').replace('lb', '').replace('LB', '')
        cleaned = cleaned.strip()
        
        # Avery format often has: ST,GS,+001234 or ST GS +001234
        # Look for patterns with leading zeros and signs
        
        # Try to find number patterns - improved regex
        # Matches: +123.45, -123.45, 123.45, 123, +001234, etc.
        patterns = [
            r"[+-]?\d+\.\d+",      # Float with decimal: +123.45, 123.45
            r"[+-]?\d+",            # Integer: +123, 123, +001234
            r"\d+\.\d+",            # Float without sign: 123.45
            r"\d+",                 # Integer without sign: 123
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, cleaned)
            if matches:
                try:
                    # CRITICAL FIX: Return the FIRST number found, not the maximum!
                    # The first number is most likely the actual weight
                    # Using max() was causing it to pick "55" over "0"
                    print(f"DEBUG parse_weight: Found matches {matches} in '{cleaned}'")
                    weight = float(matches[0])  # Take FIRST match, not max
                    print(f"DEBUG parse_weight: Returning {abs(weight)}")
                    return abs(weight)
                except ValueError:
                    continue
        
        # Try to extract numbers from comma-separated format (ST,GS,+001234)
        # Look for patterns like: +001234, +1234, etc.
        comma_parts = cleaned.split(',')
        for part in comma_parts:
            part = part.strip()
            # Look for signed numbers
            match = re.search(r'[+-]?\d+\.?\d*', part)
            if match:
                try:
                    weight = float(match.group())
                    # Return absolute value - zero is a valid weight!
                    return abs(weight)
                except ValueError:
                    continue
        
        # If no pattern matched, try direct conversion after cleaning
        try:
            # Remove all non-numeric characters except decimal point, minus, and plus
            numeric_str = re.sub(r'[^\d\.\-+]', '', cleaned)
            # Remove multiple signs
            numeric_str = re.sub(r'[+-]+', lambda m: m.group(0)[-1] if m.group(0) else '', numeric_str)
            if numeric_str and re.search(r'\d', numeric_str):
                weight = float(numeric_str)
                return abs(weight)
        except ValueError:
            pass
        
        return None

    @staticmethod
    def get_available_ports():
        return [port.device for port in serial.tools.list_ports.comports()]
