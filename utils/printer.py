from reportlab.lib.pagesizes import A4, portrait
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib import colors
import os
import datetime
from config import TICKETS_DIR
from database.models import SettingsModel

# In‑built print format names
PRINTER_FORMAT_TVS_MSP_250_STAR = "TVS MSP 250 Star"
PRINTER_FORMAT_TVS_MSP_430_STAR = "TVS MSP 430 STAR"

# List of all supported formats (currently both share the same layout, with
# MSP 430 having customized positioning/spacing for bill printing).
SUPPORTED_PRINTER_FORMATS = [
    PRINTER_FORMAT_TVS_MSP_250_STAR,
    PRINTER_FORMAT_TVS_MSP_430_STAR,
]

# Default in‑built print format name for the current layouts
DEFAULT_PRINTER_FORMAT = PRINTER_FORMAT_TVS_MSP_250_STAR


class TicketPrinter:
    """
    Printer class for generating weighment slips in FinSoft-style format.
    Supports both PDF generation and direct printing.
    """
    
    def __init__(self, output_dir=None, format_name=None):
        """Initialize printer with output directory and named format."""
        if output_dir is None:
            self.output_dir = TICKETS_DIR
        else:
            self.output_dir = output_dir
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
        self.settings_model = SettingsModel()
        # Determine active format, falling back to settings or default.
        if format_name is None:
            format_name = self.settings_model.get_setting("printer_format", DEFAULT_PRINTER_FORMAT)
        # Validate against supported formats
        if format_name not in SUPPORTED_PRINTER_FORMATS:
            format_name = DEFAULT_PRINTER_FORMAT
        # The current bill/report layouts are registered under this format name.
        self.format_name = format_name

    @staticmethod
    def get_available_formats():
        """Return list of available in‑built printer formats."""
        return SUPPORTED_PRINTER_FORMATS.copy()

    def _format_date(self, dt):
        """Format datetime to DD/MM/YYYY format."""
        if dt is None:
            return ""
        if isinstance(dt, str):
            try:
                dt = datetime.datetime.strptime(dt.split()[0], "%Y-%m-%d")
            except:
                return dt.split()[0] if " " in dt else dt
        return dt.strftime("%d/%m/%Y")

    def _format_time(self, dt):
        """Format datetime to HH:MM:SS or HH:MM format."""
        if dt is None:
            return ""
        if isinstance(dt, str):
            if " " in dt:
                time_part = dt.split()[1]
                if len(time_part) >= 5:
                    return time_part[:5]  # HH:MM
                return time_part
            return dt
        return dt.strftime("%H:%M:%S")

    def _format_weight(self, weight, decimals=2):
        """Format weight value with specified decimal places."""
        if weight is None:
            return "0.00"
        try:
            return f"{float(weight):.{decimals}f}"
        except (ValueError, TypeError):
            return "0.00"

    def _draw_spaced_text(self, painter, x, y, text, spacing_px):
        """
        Draw text character by character with manual pixel spacing (for QPainter).
        This is the most robust way to ensure spacing on dot matrix printers.
        """
        current_x = x
        for char in str(text):
            painter.drawText(int(current_x), int(y), char)
            # Advance by character width + manual pixel spacing
            char_width = painter.fontMetrics().horizontalAdvance(char)
            extra = 0 if char == " " else spacing_px
            current_x += char_width + extra

    def _draw_spaced_text_pdf(self, canvas, x, y, text, spacing_points):
        """
        Draw text character by character with manual spacing (for ReportLab Canvas).
        Bypasses setCharSpace attribute errors and ensures consistency.
        """
        current_x = x
        for char in str(text):
            canvas.drawString(current_x, y, char)
            # Advance by character width + manual points spacing
            char_width = canvas.stringWidth(char, canvas._fontname, canvas._fontsize)
            extra = 0 if char == " " else spacing_points
            current_x += char_width + extra

    def _format_amount(self, amount):
        """Format amount value."""
        if amount is None:
            return "0.00"
        try:
            return f"{float(amount):.2f}"
        except (ValueError, TypeError):
            return "0.00"

    def _validate_weight(self, weight):
        """
        Validate and sanitize weight values.
        Ensures weight is a valid non-negative float.
        
        Args:
            weight: Weight value (can be None, string, or numeric)
            
        Returns:
            float: Validated weight value (>= 0.0)
        """
        if weight is None:
            return 0.0
        try:
            val = float(weight)
            # Ensure non-negative
            return max(0.0, val)
        except (ValueError, TypeError):
            return 0.0

    def _calculate_weights(self, ticket_data):
        """
        Centralized weight calculation logic with proper validation.
        Single source of truth: gross = max(1st,2nd), tare = min(1st,2nd), net = |1st-2nd|.
        All values rounded to 2 decimals to match DB and avoid display mismatch.
        
        Args:
            ticket_data: Dictionary containing first_weight, second_weight, net_weight
            
        Returns:
            tuple: (gross_weight, tare_weight, net_weight) as floats
        """
        first_weight = self._validate_weight(ticket_data.get('first_weight'))
        second_weight = self._validate_weight(ticket_data.get('second_weight'))
        net_weight_db = self._validate_weight(ticket_data.get('net_weight'))
        
        if first_weight > 0 and second_weight > 0:
            gross_weight = round(max(first_weight, second_weight), 2)
            tare_weight = round(min(first_weight, second_weight), 2)
            net_weight = round(abs(first_weight - second_weight), 2)
        elif first_weight > 0:
            gross_weight = round(first_weight, 2)
            tare_weight = 0.0
            net_weight = round(net_weight_db, 2) if net_weight_db > 0 else round(first_weight, 2)
        elif second_weight > 0:
            gross_weight = round(second_weight, 2)
            tare_weight = 0.0
            net_weight = round(net_weight_db, 2) if net_weight_db > 0 else round(second_weight, 2)
        else:
            gross_weight = 0.0
            tare_weight = 0.0
            net_weight = round(net_weight_db, 2)
        
        return gross_weight, tare_weight, net_weight

    def _extract_datetime_for_print(self, ticket_data):
        """
        Extract the appropriate datetime for printing.
        Prefers second weight time, falls back to first weight time, then current time.
        
        Args:
            ticket_data: Dictionary containing datetime information
            
        Returns:
            datetime: Datetime object to use for printing
        """
        second_time = ticket_data.get('second_weight_time')
        first_time = ticket_data.get('first_weight_time')
        dt_for_print = second_time if second_time else first_time
        if not dt_for_print:
            dt_for_print = datetime.datetime.now()
        return dt_for_print

    def _extract_report_row_data(self, row):
        """
        Safely extract and format report row data with validation.
        
        Args:
            row: Database row tuple/list
            
        Returns:
            list: Formatted values for report columns
        """
        def get_val(idx, default=""):
            """Safely get value from row by index."""
            try:
                val = row[idx]
                return str(val) if val is not None else default
            except (IndexError, TypeError):
                return default
        
        # Extract date/time with proper formatting
        # Prefer second weight time (idx 8), fall back to first weight time (idx 6)
        dt_raw = get_val(8) if get_val(8) else get_val(6)
        formatted_date = self._format_date(dt_raw)
        formatted_time = self._format_time(dt_raw)
        dt_str = f"{formatted_date} {formatted_time}" if formatted_date else ""
        
        # Build row data: [Ticket, Vehicle, 1st Wt, 2nd Wt, Material, Net Wt, Amount, Date & Time]
        vals = [
            get_val(1),       # Ticket number
            get_val(2),       # Vehicle number
            get_val(5),       # First Weight
            get_val(7),       # Second Weight
            get_val(4)[:15],  # Material (truncated to 15 chars)
            get_val(9),       # Net Weight
            get_val(13),      # Amount
            dt_str            # Date & Time (formatted)
        ]
        
        return vals

    def generate_ticket(self, ticket_data):
        """
        Generate PDF weighment slip in FinSoft-style format.
        
        ticket_data: dict containing:
            - ticket_no: Ticket/Bill number
            - vehicle_no: Vehicle number
            - customer_name: Customer/Supplier name
            - material_name: Product/Material name
            - first_weight: First weight value
            - first_weight_time: First weight datetime
            - second_weight: Second weight value (optional)
            - second_weight_time: Second weight datetime (optional)
            - net_weight: Net weight (calculated if not provided)
            - amount: Bill amount
            - operator_name: Operator name
            - company_name: Company name (optional, fetched from settings if not provided)
            - address: Company address (optional)
            - city: Company city (optional)
        """
        ticket_no = ticket_data.get('ticket_no')
        filename = os.path.join(self.output_dir, f"Ticket_{ticket_no}.pdf")
        
        # Get company info from ticket_data or settings
        company_name = ticket_data.get('company_name') or self.settings_model.get_setting("company_name", "My Company")
        address = ticket_data.get('address') or self.settings_model.get_setting("company_address", "")
        city = ticket_data.get('city') or self.settings_model.get_setting("company_city", "")
        
        # Create PDF canvas
        c = canvas.Canvas(filename, pagesize=portrait(A4))
        width, height = A4
        if self.format_name == PRINTER_FORMAT_TVS_MSP_430_STAR:
            gaps_mm = [2, 2, 3, 3, 3, 5, 5, 7]
        else:   
            gaps_mm = [1, 1, 2, 3, 3, 3, 4, 4]
        # Column positions and top gap depend on printer format
        if self.format_name == PRINTER_FORMAT_TVS_MSP_430_STAR:
            # MSP 430: 10mm extra gap from top, columns at 15mm / 75mm / 165mm
            x_offsets_mm = [18, 100, 170]
            base_y = height - 25 * mm  # original 15mm + extra 10mm
        else:
            # MSP 250 (original layout)
            x_offsets_mm = [37, 160, 280]
            base_y = height - 15 * mm
        line_height = 7*mm
        
        # Use centralized calculation method
        gross_weight, tare_weight, net_weight_val = self._calculate_weights(ticket_data)
        
        # Use centralized datetime extraction method
        dt_for_print = self._extract_datetime_for_print(ticket_data)
        
        # Debug logging
        from logger import log
        log(f"PDF Generation - First: {ticket_data.get('first_weight')}, Second: {ticket_data.get('second_weight')}, Net (from DB): {ticket_data.get('net_weight')}, Net (calculated): {net_weight_val}, Gross: {gross_weight}, Tare: {tare_weight}")

        # Format date and time for printing
        val_date = self._format_date(dt_for_print)
        val_time = self._format_time(dt_for_print)

        values_to_print = [
            str(ticket_data.get('ticket_no', '')),      # 1) Ticket No
            val_date,                                   # 2) Date
            val_time,                                   # 3) Time
            str(ticket_data.get('vehicle_no', '')),     # 4) Vehicle No
            str(ticket_data.get('material_name', '')),  # 5) Material
            self._format_amount(ticket_data.get('amount', 0.0)), # 6) Amount
            self._format_weight(gross_weight),          # 7) Gross Weight
            self._format_weight(tare_weight),           # 8) Tare Weight
            self._format_weight(net_weight_val)         # 9) Net Weight
        ]
        
        if self.format_name == PRINTER_FORMAT_TVS_MSP_430_STAR:
            # MSP 430: increase font size and thickness for bill printing
            c.setFont("Helvetica-Bold", 14)
        else:
            c.setFont("Helvetica", 12)  # Use normal font weight for dot matrix clarity
        
        # Base character spacing for MSP 250
        char_spacing_pdf = 2
        # MSP 430: decrease overall letter spacing by 25%
        if self.format_name == PRINTER_FORMAT_TVS_MSP_430_STAR:
            char_spacing_pdf *= 0.2

        for x_off in x_offsets_mm:
            x_left = x_off * mm
            y = base_y
            
            for i, val in enumerate(values_to_print):
                self._draw_spaced_text_pdf(c, x_left, y, val, char_spacing_pdf)
                
                # Calculate gap for next line
                if i < len(gaps_mm):
                    current_gap = gaps_mm[i] * mm
                else:
                    current_gap = 0
                    
                y -= (line_height + current_gap)

        """
        # ============================================
        # HEADER SECTION (COMMENTED OUT FOR CUSTOM 9-FIELD LAYOUT)
        # ============================================
        # c.setFont("Helvetica-Bold", 16)
        # c.drawString(x_left, y, company_name.upper())
        # y -= line_height
        # 
        # if address:
        #     c.setFont("Helvetica", 10)
        #     c.drawString(x_left, y, address)
        #     y -= line_height * 0.8
        # 
        # if city:
        #     c.setFont("Helvetica", 10)
        #     c.drawString(x_left, y, city)
        #     y -= line_height * 1.2
        # 
        # # ============================================
        # # BILL TYPE & NUMBER
        # # ============================================
        # c.setFont("Helvetica-Bold", 14)
        # c.drawCentredString(width / 2, y, "WEIGHMENT SLIP")
        # y -= line_height * 1.2
        # 
        # c.setFont("Helvetica-Bold", 11)
        # bill_no_text = f"Bill No: {ticket_no}"
        # c.drawString(x_left, y, bill_no_text)
        # y -= line_height * 1.5
        # 
        # # ============================================
        # # DATE & TIME INFORMATION
        # # ============================================
        # # Determine which datetime to use (prefer second weight time for completed tickets)
        # first_time = ticket_data.get('first_weight_time')
        # second_time = ticket_data.get('second_weight_time')
        # dt_for_print = second_time if second_time else first_time
        # 
        # if dt_for_print:
        #     date_str = self._format_date(dt_for_print)
        #     time_str = self._format_time(dt_for_print)
        # else:
        #     now = datetime.datetime.now()
        #     date_str = self._format_date(now)
        #     time_str = self._format_time(now)
        # 
        # c.setFont("Helvetica", 10)
        # c.drawString(x_left, y, f"Date  : {date_str}")
        # c.drawString(x_right, y, f"Time  : {time_str}")
        # y -= line_height
        # 
        # # Transaction No (using ticket_no)
        # c.drawString(x_left, y, f"Transaction No: {ticket_no}")
        # y -= line_height * 1.5
        # 
        # # ============================================
        # # VEHICLE & CUSTOMER INFORMATION
        # # ============================================
        # field_gap = 10 * mm  # 1 cm gap
        # 
        # c.setFont("Helvetica", 10)
        # vehicle_no = ticket_data.get('vehicle_no', '')
        # c.drawString(x_left, y, f"Vehicle No.    : {vehicle_no}")
        # y -= (line_height + field_gap)
        # 
        # customer_name = ticket_data.get('customer_name', '')
        # c.drawString(x_left, y, f"Supp./Cust.    : {customer_name}")
        # y -= (line_height + field_gap)
        # 
        # material_name = ticket_data.get('material_name', '')
        # c.drawString(x_left, y, f"Product        : {material_name}")
        # y -= (line_height + field_gap)
        # 
        # amount = self._format_amount(ticket_data.get('amount', 0.0))
        # c.drawString(x_left, y, f"Amount         : Rs. {amount}")
        # y -= (line_height * 1.5 + field_gap)
        # 
        # # ============================================
        # # WEIGHT INFORMATION
        # # ============================================
        # first_weight = ticket_data.get('first_weight')
        # second_weight = ticket_data.get('second_weight')
        # net_weight = ticket_data.get('net_weight')
        # 
        # # Calculate net weight if not provided
        # if net_weight is None and first_weight is not None and second_weight is not None:
        #     net_weight = abs(float(first_weight) - float(second_weight))
        # 
        # field_gap = 10 * mm
        # 
        # # First Weight
        # if first_weight is not None:
        #     c.setFont("Helvetica-Bold", 11)
        #     first_wt_str = self._format_weight(first_weight)
        #     c.drawString(x_left, y, f"First Weight   : {first_wt_str} Kg")
        #     y -= (line_height * 1.2 + 10 * mm)
        #     
        #     # Show first weight date/time if available
        #     if first_time:
        #         c.setFont("Helvetica", 9)
        #         first_date = self._format_date(first_time)
        #         first_time_str = self._format_time(first_time)
        #         c.drawString(x_left + 5*mm, y, f"First Wt. Date: {first_date}  Time: {first_time_str}")
        #         y -= line_height * 0.8
        # 
        # # Second Weight
        # if second_weight is not None:
        #     c.setFont("Helvetica-Bold", 11)
        #     second_wt_str = self._format_weight(second_weight)
        #     c.drawString(x_left, y, f"Second Weight  : {second_wt_str} Kg")
        #     y -= (line_height * 1.2 + 10 * mm)
        #     
        #     # Show second weight date/time if available
        #     if second_time:
        #         c.setFont("Helvetica", 9)
        #         second_date = self._format_date(second_time)
        #         second_time_str = self._format_time(second_time)
        #         c.drawString(x_left + 5*mm, y, f"Second Wt. Date: {second_date}  Time: {second_time_str}")
        #         y -= line_height * 0.8
        # 
        # # Separator line
        # y -= line_height * 0.5
        # c.setStrokeColor(colors.black)
        # c.line(x_left, y, width - 20*mm, y)
        # y -= line_height * 0.5
        # 
        # # Net Weight (emphasized)
        # if net_weight is not None:
        #     c.setFont("Helvetica-Bold", 12)
        #     net_wt_str = self._format_weight(net_weight)
        #     c.drawString(x_left, y, f"Net Weight     : {net_wt_str} Kg")
        #     y -= (line_height * 1.2 + 10 * mm)
        # 
        # # Double line separator
        # y -= line_height * 0.3
        # c.setLineWidth(1.5)
        # c.line(x_left, y, width - 20*mm, y)
        # y -= line_height * 0.3
        # 
        # # ============================================
        # # FOOTER SECTION - Signature
        # # ============================================
        # y -= line_height * 1.5
        # c.setFont("Helvetica", 9)
        # operator_name = ticket_data.get('operator_name', '')
        # if operator_name:
        #     c.drawString(x_left, y, f"Operator: {operator_name}")
        #     y -= line_height
        # 
        # # Signature line
        # y -= line_height * 1.5
        # c.setFont("Helvetica", 10)
        # c.drawString(x_left, y, "Signature:")
        # y -= line_height * 2
        # c.line(x_left, y, x_left + 60*mm, y)
        """
        
        # Save PDF
        c.save()
        return filename

    def print_ticket_direct(self, ticket_data):
        """
        Print weighment slip directly to printer.
        Uses A4 portrait format similar to PDF generation.
        """
        from PyQt6.QtPrintSupport import QPrinter, QPrintDialog
        from PyQt6.QtGui import QPainter, QFont, QPen, QColor, QPageSize, QPageLayout
        from PyQt6.QtCore import QSizeF, QMarginsF, Qt
        
        printer_name = self.settings_model.get_setting("printer_name")
        
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        if printer_name:
            printer.setPrinterName(printer_name)
        
        # MSP 430: use a short custom page height so paper feeds only to end of content (~94mm),
        # not a full A4 297mm. Adjust height_mm up/down in 5mm steps if feed is too short/long.
        # MSP 250: keep original 297mm height.
        if self.format_name == PRINTER_FORMAT_TVS_MSP_430_STAR:
            page_size = QPageSize(QSizeF(250, 155), QPageSize.Unit.Millimeter)  # 175mm tall = desired paper feed
        else:
            page_size = QPageSize(QSizeF(250, 297), QPageSize.Unit.Millimeter)
        printer.setPageSize(page_size)
        printer.setPageOrientation(QPageLayout.Orientation.Portrait)
        
        # MSP 430: zero top/bottom margins so the page height (155mm) maps DIRECTLY to the
        # total paper feed per job — no driver margin interference, no TOF-seek reversal.
        # -50mm right margin extends the printable width so the 3rd column at 170mm prints fully.
        if self.format_name == PRINTER_FORMAT_TVS_MSP_430_STAR:
            printer.setPageMargins(QMarginsF(0, 0, 0, 0), QPageLayout.Unit.Millimeter)
        else:
            printer.setPageMargins(QMarginsF(10, 10, 0, 10), QPageLayout.Unit.Millimeter)  # Right margin 0 — TVS Star prints to edge
        
        painter = QPainter()
        if not painter.begin(printer):
            return False
        
        # Get page dimensions in pixels
        page_rect = painter.viewport()
        page_width = page_rect.width()
        page_height = page_rect.height()
        
        # Convert mm to pixels based on printer resolution
        # 1 inch = 25.4 mm
        dpi_x = printer.logicalDpiX()
        dpi_y = printer.logicalDpiY()
        mm_to_px_x = dpi_x / 25.4
        mm_to_px_y = dpi_y / 25.4
        
        # Date/Time separated: gaps_mm = [1, 1, 2, 3, 3, 3, 4, 4]
        if self.format_name == PRINTER_FORMAT_TVS_MSP_430_STAR:
            gaps_mm = [1, 1, 2, 3, 3, 3, 6, 7]
        else:
            gaps_mm = [1, 1, 2, 3, 3, 3, 4, 4]
        # Column positions and top gap depend on printer format
        if self.format_name == PRINTER_FORMAT_TVS_MSP_430_STAR:
            # MSP 430: 10mm gap from the top, columns at 15mm / 75mm / 165mm (right border extended via negative margin)
            x_offsets_mm = [20, 100, 175]
            base_y = 10 * mm_to_px_y
        else:
            # MSP 250 (original layout)
            x_offsets_mm = [37, 160, 282]
            base_y = 0 * mm_to_px_y
        # MSP 430: larger line height for more spacing between rows; MSP 250: original 7mm
        if self.format_name == PRINTER_FORMAT_TVS_MSP_430_STAR:
            line_height = 8 * mm_to_px_y
        else:
            line_height = 7 * mm_to_px_y
        
        # Use centralized calculation method
        gross_weight, tare_weight, net_weight_val = self._calculate_weights(ticket_data)
        
        # Use centralized datetime extraction method
        dt_for_print = self._extract_datetime_for_print(ticket_data)
        
        # Debug logging
        from logger import log
        log(f"Direct Print - First: {ticket_data.get('first_weight')}, Second: {ticket_data.get('second_weight')}, Net (from DB): {ticket_data.get('net_weight')}, Net (calculated): {net_weight_val}, Gross: {gross_weight}, Tare: {tare_weight}")

        # Format date and time for printing
        val_date = self._format_date(dt_for_print)
        val_time = self._format_time(dt_for_print)

        values_to_print = [
            str(ticket_data.get('ticket_no', '')),      # 1) Ticket No
            val_date,                                   # 2) Date
            val_time,                                   # 3) Time
            str(ticket_data.get('vehicle_no', '')),     # 4) Vehicle No
            str(ticket_data.get('material_name', '')),  # 5) Material
            self._format_amount(ticket_data.get('amount', 0.0)), # 6) Amount
            self._format_weight(gross_weight),          # 7) Gross Weight
            self._format_weight(tare_weight),           # 8) Tare Weight
            self._format_weight(net_weight_val)         # 9) Net Weight
        ]
        
        if self.format_name == PRINTER_FORMAT_TVS_MSP_430_STAR:
            # MSP 430: increase font size and thickness for bill printing
            font_main = QFont("Courier New", 13, QFont.Weight.Bold)
        else:
            font_main = QFont("Courier New", 11, QFont.Weight.Normal)
        painter.setFont(font_main)
        
        # Manual spacing in pixels for MSP 250
        char_spacing_px = 2.25 * mm_to_px_x
        # MSP 430: decrease overall letter spacing by 25%
        if self.format_name == PRINTER_FORMAT_TVS_MSP_430_STAR:
            char_spacing_px = 0

        for x_off in x_offsets_mm:
            x_left = x_off * mm_to_px_x
            y = base_y
            
            for i, val in enumerate(values_to_print):
                # Use manual character spacing for dot matrix clarity
                self._draw_spaced_text(painter, x_left, y, val, char_spacing_px)
                
                # Calculate gap for next line
                if i < len(gaps_mm):
                    # Apply gap scalable by Y DPI
                    current_gap = gaps_mm[i] * mm_to_px_y
                else:
                    current_gap = 0
                    
                y += (line_height + current_gap)

        # Paper feed is controlled by the page height (140mm for MSP 430, 297mm for MSP 250).
        # No artificial spacer needed — the printer feeds naturally to end-of-page.

        # ============================================
        # HEADER SECTION (COMMENTED OUT FOR CUSTOM 9-FIELD LAYOUT)
        # ============================================
        # font_bold_large = QFont("Arial", 16, QFont.Weight.Bold)
        # font_bold = QFont("Arial", 11, QFont.Weight.Bold)
        # font_normal = QFont("Arial", 10)
        # font_small = QFont("Arial", 9)
        # 
        # painter.setFont(font_bold_large)
        # painter.drawText(int(x_left), int(y), company_name.upper())
        # y += line_height * 1.2
        # 
        # if address:
        #     painter.setFont(font_normal)
        #     painter.drawText(int(x_left), int(y), address)
        #     y += line_height * 0.8
        # 
        # if city:
        #     painter.setFont(font_normal)
        #     painter.drawText(int(x_left), int(y), city)
        #     y += line_height * 1.2
        # 
        # # WEIGHMENT SLIP title
        # painter.setFont(font_bold)
        # title_rect = painter.fontMetrics().boundingRect("WEIGHMENT SLIP")
        # title_x = (page_width - title_rect.width()) / 2
        # painter.drawText(int(title_x), int(y), "WEIGHMENT SLIP")
        # y += line_height * 1.2
        # 
        # # Bill No
        # bill_no_text = f"Bill No: {ticket_data.get('ticket_no', '')}"
        # painter.drawText(int(x_left), int(y), bill_no_text)
        # y += line_height * 1.5
        # 
        # # ============================================
        # # DATE & TIME
        # # ============================================
        # first_time = ticket_data.get('first_weight_time')
        # second_time = ticket_data.get('second_weight_time')
        # dt_for_print = second_time if second_time else first_time
        # 
        # if dt_for_print:
        #     date_str = self._format_date(dt_for_print)
        #     time_str = self._format_time(dt_for_print)
        # else:
        #     now = datetime.datetime.now()
        #     date_str = self._format_date(now)
        #     time_str = self._format_time(now)
        # 
        # painter.setFont(font_normal)
        # painter.drawText(int(x_left), int(y), f"Date  : {date_str}")
        # painter.drawText(int(x_right), int(y), f"Time  : {time_str}")
        # y += line_height
        # 
        # painter.drawText(int(x_left), int(y), f"Transaction No: {ticket_data.get('ticket_no', '')}")
        # y += line_height * 1.5
        # 
        # # ============================================
        # # VEHICLE & CUSTOMER INFO
        # # ============================================
        # field_gap = 10 * mm_to_px_y  # 1 cm gap
        # 
        # painter.drawText(int(x_left), int(y), f"Vehicle No.    : {ticket_data.get('vehicle_no', '')}")
        # y += (line_height + field_gap)
        # 
        # painter.drawText(int(x_left), int(y), f"Supp./Cust.    : {ticket_data.get('customer_name', '')}")
        # y += (line_height + field_gap)
        # 
        # painter.drawText(int(x_left), int(y), f"Product        : {ticket_data.get('material_name', '')}")
        # y += (line_height + field_gap)
        # 
        # amount = self._format_amount(ticket_data.get('amount', 0.0))
        # painter.drawText(int(x_left), int(y), f"Amount         : Rs. {amount}")
        # y += (line_height * 1.5 + field_gap)
        # 
        # # ============================================
        # # WEIGHT INFORMATION
        # # ============================================
        # first_weight = ticket_data.get('first_weight')
        # second_weight = ticket_data.get('second_weight')
        # net_weight = ticket_data.get('net_weight')
        # 
        # if net_weight is None and first_weight is not None and second_weight is not None:
        #     net_weight = abs(float(first_weight) - float(second_weight))
        # 
        # if first_weight is not None:
        #     painter.setFont(font_bold)
        #     first_wt_str = self._format_weight(first_weight)
        #     painter.drawText(int(x_left), int(y), f"First Weight   : {first_wt_str} Kg")
        #     y += (line_height * 1.2 + 10 * mm_to_px_y)
        #     
        #     if first_time:
        #         painter.setFont(font_small)
        #         first_date = self._format_date(first_time)
        #         first_time_str = self._format_time(first_time)
        #         painter.drawText(int(x_left + 5*mm_to_px_y), int(y), f"First Wt. Date: {first_date}  Time: {first_time_str}")
        #         y += line_height * 0.8
        # 
        # if second_weight is not None:
        #     painter.setFont(font_bold)
        #     second_wt_str = self._format_weight(second_weight)
        #     painter.drawText(int(x_left), int(y), f"Second Weight  : {second_wt_str} Kg")
        #     y += (line_height * 1.2 + 10 * mm_to_px_y)
        #     
        #     if second_time:
        #         painter.setFont(font_small)
        #         second_date = self._format_date(second_time)
        #         second_time_str = self._format_time(second_time)
        #         painter.drawText(int(x_left + 5*mm_to_px_y), int(y), f"Second Wt. Date: {second_date}  Time: {second_time_str}")
        #         y += line_height * 0.8
        # 
        # # Separator line
        # y += line_height * 0.5
        # painter.setPen(QPen(QColor(Qt.GlobalColor.black), 1))
        # painter.drawLine(int(x_left), int(y), int(page_width - 20*mm_to_px_y), int(y))
        # y += line_height * 0.5
        # 
        # # Net Weight
        # if net_weight is not None:
        #     font_net = QFont("Arial", 12, QFont.Weight.Bold)
        #     painter.setFont(font_net)
        #     net_wt_str = self._format_weight(net_weight)
        #     painter.drawText(int(x_left), int(y), f"Net Weight     : {net_wt_str} Kg")
        #     y += (line_height * 1.2 + 10 * mm_to_px_y)
        # 
        # # Double line
        # y += line_height * 0.3
        # painter.setPen(QPen(QColor(Qt.GlobalColor.black), 2))
        # painter.drawLine(int(x_left), int(y), int(page_width - 20*mm_to_px_y), int(y))
        # y += line_height * 0.3
        # 
        # # ============================================
        # # FOOTER
        # # ============================================
        # y += line_height * 1.5
        # painter.setFont(font_small)
        # operator_name = ticket_data.get('operator_name', '')
        # if operator_name:
        #     painter.drawText(int(x_left), int(y), f"Operator: {operator_name}")
        #     y += line_height
        # 
        # # Signature line
        # y += line_height * 1.5
        # painter.setFont(font_normal)
        # painter.drawText(int(x_left), int(y), "Signature:")
        # y += line_height * 2
        # painter.setPen(QPen(QColor(Qt.GlobalColor.black), 1))
        # painter.drawLine(int(x_left), int(y), int(x_left + 60*mm_to_px_y), int(y))
        
        
        painter.end()
        return True

    def generate_report(self, data, start_date, end_date, stats):
        """
        Generate a PDF report for the given data and stats.
        Keeps the existing report format.
        """
        filename = os.path.join(self.output_dir, f"Report_{start_date}_{end_date}.pdf")
        
        c = canvas.Canvas(filename, pagesize=portrait(A4))
        width, height = A4
        
        # Header
        settings = SettingsModel()
        company_name = settings.get_setting("company_name", "My Company")
        
        c.setFont("Helvetica", 18)
        c.drawCentredString(width / 2, height - 20*mm, f"{company_name} - Weighing Report")
        
        c.setFont("Helvetica", 12)
        c.drawCentredString(width / 2, height - 30*mm, f"Period: {start_date} to {end_date}")
        
        # Stats
        y = height - 50*mm
        c.setFont("Helvetica", 12)
        c.drawString(30*mm, y, f"Total Weighments: {stats['total_count']}")
        c.drawString(110*mm, y, f"Total Income: Rs. {stats['total_income']:.2f}")
        y -= 10*mm
        
        # Table Header
        headers = ["Ticket", "Vehicle", "Customer", "Material", "Net Wt", "Amount", "Date"]
        col_widths = [20*mm, 30*mm, 30*mm, 30*mm, 25*mm, 25*mm, 30*mm]
        x_start = 10*mm
        
        c.setFont("Helvetica", 10)
        char_spacing_pdf = 1.5
        # MSP 430: decrease report letter spacing by 30%
        if self.format_name == PRINTER_FORMAT_TVS_MSP_430_STAR:
            char_spacing_pdf *= 0.7
        x = x_start
        for i, h in enumerate(headers):
            self._draw_spaced_text_pdf(c, x, y, h, char_spacing_pdf)
            x += col_widths[i]
            
        y -= 5*mm
        c.line(x_start, y, width - 10*mm, y)
        y -= 5*mm
        
        # Table Data
        c.setFont("Helvetica", 9)
        for row in data:
            if y < 20*mm:
                c.showPage()
                y = height - 20*mm
                c.setFont("Helvetica", 9)
                char_spacing_pdf = 1.5
                if self.format_name == PRINTER_FORMAT_TVS_MSP_430_STAR:
                    char_spacing_pdf *= 0.7
            
            def get_val(idx):
                try:
                    return str(row[idx]) if row[idx] is not None else ""
                except IndexError:
                    return ""

            vals = [
                get_val(1),  # Ticket
                get_val(2),  # Vehicle
                get_val(3),  # Customer
                get_val(4),  # Material
                get_val(9),  # Net Wt
                get_val(13), # Amount
                get_val(6).split()[0] if get_val(6) else ""  # Date
            ]
            
            x = x_start
            for i, v in enumerate(vals):
                self._draw_spaced_text_pdf(c, x, y, v[:15], char_spacing_pdf)  # Truncate if too long
                x += col_widths[i]
            y -= 5*mm
            
        c.save()
        return filename

    def print_report_direct(self, data, start_date, end_date, stats, filters=None):
        """
        Print report directly to printer using QPainter.
        """
        from PyQt6.QtPrintSupport import QPrinter
        from PyQt6.QtGui import QPainter, QFont, QPageSize, QPageLayout
        from PyQt6.QtCore import QMarginsF
        
        printer_name = self.settings_model.get_setting("printer_name")
        
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        if printer_name:
            printer.setPrinterName(printer_name)
        
        # Set A4 portrait
        page_size = QPageSize(QPageSize.PageSizeId.A4)
        printer.setPageSize(page_size)
        printer.setPageOrientation(QPageLayout.Orientation.Portrait)
        # MSP 430: 0mm left margin so printing starts at the left border
        if self.format_name == PRINTER_FORMAT_TVS_MSP_430_STAR:
            printer.setPageMargins(QMarginsF(0, 10, 0, 0), QPageLayout.Unit.Millimeter)
        else:
            printer.setPageMargins(QMarginsF(10, 10, 10, 10), QPageLayout.Unit.Millimeter)
        
        painter = QPainter()
        if not painter.begin(printer):
            return False
            
        # Metrics
        dpi_y = printer.logicalDpiY()
        dpi_x = printer.logicalDpiX()
        mm_to_px_y = dpi_y / 25.4
        mm_to_px_x = dpi_x / 25.4
        
        # Define page dimensions in pixels for A4
        page_width = 250 * mm_to_px_x
        page_height = 297 * mm_to_px_y
        
        # Fonts - Courier New is much more legible on dot matrix printers
        font_title = QFont("Courier New", 18, QFont.Weight.Normal)
        font_header = QFont("Courier New", 12, QFont.Weight.Normal)
        font_row = QFont("Courier New", 11, QFont.Weight.Normal)
        
        # Manual spacing for report (slightly smaller gap than bill)
        char_spacing_px = 1.5 * mm_to_px_x
        # MSP 430: decrease report letter spacing by 25%
        if self.format_name == PRINTER_FORMAT_TVS_MSP_430_STAR:
            char_spacing_px *= 0.15
        
        # Line Spacing +2 (Increase from 6 to 8)
        line_height = 5 * mm_to_px_y
        y = 10 * mm_to_px_y
        
        # Columns: ticketno, vehicle no, first weight, second weight, material, net weight, amount, date with time
        col_headers = ["S.No", "Vehicle", "1st Wt", "2nd Wt", "Material", "Net Wt", "Amount", "Date & Time"]
        # Adjusted widths with proper spacing between columns to prevent overlapping
        # Column widths in mm (vehicle column given extra width)
        # col_widths_mm = [15, 55, 30, 30, 40, 30, 30, 70]
        if self.format_name == PRINTER_FORMAT_TVS_MSP_430_STAR:
            col_widths_mm = [ 10, 37, 24, 23, 20, 20, 20, 60 ]
                        # col_widths_mm = [ 10, 37, 24, 23, 40, 20, 20, 25 ]

        else:
            col_widths_mm = [15, 55, 30, 30, 40, 30, 30, 70]
        col_widths_px = [w * mm_to_px_x for w in col_widths_mm]
        # Spacing between columns in mm (adds gap to prevent overlapping)

        col_spacing_mm = 3  # 3mm spacing between columns
        col_spacing_px = col_spacing_mm * mm_to_px_x
        
        # MSP 430: start from left border (x=0), MSP 250: 10mm indent
        x_start = 0 * mm_to_px_x if self.format_name == PRINTER_FORMAT_TVS_MSP_430_STAR else 10 * mm_to_px_x
        
        def draw_header(current_y, is_first_page=False):
             # Company Name
            company_name = self.settings_model.get_setting("company_name", "My Company")
            painter.setFont(font_title)
            # Use manual spacing for title
            self._draw_spaced_text(painter, x_start, current_y, f"{company_name} - Weighing Report", char_spacing_px * 2)
            current_y += line_height * 1.5
            
            # Subtitle (Period + Filters)
            painter.setFont(font_header)
            filter_text = f"Period: {start_date} to {end_date}"
            if filters:
                 parts = []
                 if filters.get('vehicle'): parts.append(f"Veh: {filters['vehicle']}")
                 if filters.get('customer') and filters['customer'] != "All": parts.append(f"Cust: {filters['customer']}")
                 if filters.get('material') and filters['material'] != "All": parts.append(f"Mat: {filters['material']}")
                 if parts:
                     filter_text += " | " + " | ".join(parts)
            
            self._draw_spaced_text(painter, x_start, current_y, filter_text, char_spacing_px)
            current_y += line_height * 1.5
            
            if is_first_page:
                # Stats
                # Stats - Increased gap between count and income
                self._draw_spaced_text(painter, x_start + 15*mm_to_px_x, current_y, f"Total Weighments: {stats['total_count']}", char_spacing_px)
                self._draw_spaced_text(painter, x_start + 120*mm_to_px_x, current_y, f"Total Income: Rs. {stats['total_income']:.2f}", char_spacing_px)
                current_y += line_height * 2
            else:
                current_y += line_height
                
            # Table Header
            painter.setFont(font_header)
            x = x_start
            for i, h in enumerate(col_headers):
                self._draw_spaced_text(painter, x, current_y, h, char_spacing_px)
                # Draw vertical separator line between columns (header section)
                col_right_x = x + col_widths_px[i]
                if i < len(col_headers) - 1:
                    sep_x = col_right_x + col_spacing_px / 2
                    painter.drawLine(
                        int(sep_x),
                        int(current_y - line_height * 0.6),
                        int(sep_x),
                        int(current_y + line_height * 0.4),
                    )
                x += col_widths_px[i] + (col_spacing_px if i < len(col_headers) - 1 else 0)
            
            current_y += line_height * 0.5
            painter.drawLine(int(x_start), int(current_y), int(page_width - x_start), int(current_y))
            current_y += line_height
            return current_y

        # Draw Header on first page
        y = draw_header(y, is_first_page=True)
        
        # Draw Table Data
        painter.setFont(font_row)
        
        for row in data:
            # Check page break
            if y > page_height - 20 * mm_to_px_y:
                printer.newPage()
                y = 10 * mm_to_px_y
                y = draw_header(y, is_first_page=False)
                painter.setFont(font_row)
            
            # Extract data using centralized helper method
            vals = self._extract_report_row_data(row)
            
            # MSP 430 report: reformat date from "DD/MM/YYYY HH:MM" -> "DD/MM HH:MM"
            if self.format_name == PRINTER_FORMAT_TVS_MSP_430_STAR and len(vals) > 7:
                dt_val = vals[7]
                if dt_val:
                    parts = dt_val.split()
                    if len(parts) >= 2:
                        vals[7] = f"{parts[0][:5]} {parts[1]}"  # "DD/MM" + " " + "HH:MM"
                    elif len(parts) == 1 and "/" in parts[0]:
                        vals[7] = parts[0][:5]  # only date, no time
            
            x = x_start
            for i, v in enumerate(vals):
                # Truncate value if it's too long to fit in column width
                max_chars = int(col_widths_mm[i] / 2)  # Approximate chars per mm
                display_val = str(v)[:max_chars] if len(str(v)) > max_chars else str(v)
                self._draw_spaced_text(painter, x, y, display_val, char_spacing_px)

                # Draw vertical separator line between columns (data rows)
                col_right_x = x + col_widths_px[i]
                if i < len(vals) - 1:
                    sep_x = col_right_x + col_spacing_px / 2
                    painter.drawLine(
                        int(sep_x),
                        int(y - line_height * 0.6),
                        int(sep_x),
                        int(y + line_height * 0.4),
                    )

                x += col_widths_px[i] + (col_spacing_px if i < len(vals) - 1 else 0)
            
            y += line_height
        
        painter.end()
        return True
