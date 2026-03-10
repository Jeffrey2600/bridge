    def print_report_direct(self, data, start_date, end_date, stats, filters=None):
        """
        Print report directly to printer using QPainter.
        """
        from PyQt6.QtPrintSupport import QPrinter, QPrintDialog
        from PyQt6.QtGui import QPainter, QFont, QPen, QColor, QPageSize, QPageLayout
        from PyQt6.QtCore import QSizeF, QMarginsF, Qt, QDate
        
        printer_name = self.settings_model.get_setting("printer_name")
        
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        if printer_name:
            printer.setPrinterName(printer_name)
        
        # Set A4 portrait
        page_size = QPageSize(QPageSize.PageSizeId.A4)
        printer.setPageSize(page_size)
        printer.setPageOrientation(QPageLayout.Orientation.Portrait)
        printer.setPageMargins(QMarginsF(10, 10, 10, 10), QPageLayout.Unit.Millimeter)
        
        painter = QPainter()
        if not painter.begin(printer):
            return False
            
        # Metrics
        dpi_y = printer.logicalDpiY()
        mm_to_px_y = dpi_y / 25.4
        page_rect = painter.viewport()
        page_width = page_rect.width()
        page_height = page_rect.height()
        
        # Fonts
        font_title = QFont("Arial", 16, QFont.Weight.Bold)
        font_header = QFont("Arial", 10, QFont.Weight.Bold)
        font_row = QFont("Arial", 9)
        font_small = QFont("Arial", 8)
        
        line_height = 6 * mm_to_px_y
        y_start = 10 * mm_to_px_y
        y = y_start
        
        # Columns: Ticket, Vehicle, Customer, Material, Net Wt, Amount, Date
        # Widths in % or px? Let's use fixed proportional widths
        # Total width approx 190mm
        col_headers = ["Ticket", "Vehicle", "Customer", "Material", "Net Wt", "Amount", "Date"]
        # Approx widths in mm: 15, 30, 35, 35, 25, 25, 25 = 190
        col_widths_mm = [15, 30, 35, 35, 25, 25, 25]
        col_widths_px = [w * (printer.logicalDpiX() / 25.4) for w in col_widths_mm]
        
        x_start = 10 * (printer.logicalDpiX() / 25.4)
        
        def draw_header(current_y):
             # Company Name
            company_name = self.settings_model.get_setting("company_name", "My Company")
            painter.setFont(font_title)
            title_rect = painter.fontMetrics().boundingRect(f"{company_name} - Weighing Report")
            painter.drawText(int((page_width - title_rect.width())/2), int(current_y), f"{company_name} - Weighing Report")
            current_y += line_height * 1.5
            
            # Subtitle (Period + Filters)
            painter.setFont(font_header)
            filter_text = f"Period: {start_date} to {end_date}"
            if filters:
                 if filters.get('vehicle'): filter_text += f" | Vehicle: {filters['vehicle']}"
                 if filters.get('customer') and filters['customer'] != "All": filter_text += f" | Cust: {filters['customer']}"
                 if filters.get('material') and filters['material'] != "All": filter_text += f" | Mat: {filters['material']}"
            
            sub_rect = painter.fontMetrics().boundingRect(filter_text)
            painter.drawText(int((page_width - sub_rect.width())/2), int(current_y), filter_text)
            current_y += line_height * 1.5
            
            # Stats (First page only? Or all? Let's do first page only for stats, header for all)
            # Actually, standard report headers usually repeat columns.
             # Table Header
            painter.setFont(font_header)
            x = x_start
            for i, h in enumerate(col_headers):
                painter.drawText(int(x), int(current_y), h)
                x += col_widths_px[i]
            
            current_y += line_height * 0.5
            painter.drawLine(int(x_start), int(current_y), int(page_width - x_start), int(current_y))
            current_y += line_height
            return current_y

        # Draw Stats on first page
        y = draw_header(y)
        
        # Stats below header on first page
        # But wait, header function is for new pages.
        # Let's separate "Report Info" from "Table Header".
        
        # Draw stats
        painter.setFont(font_header)
        painter.drawText(int(x_start + 20*mm_to_px_y), int(y), f"Total Weighments: {stats['total_count']}")
        painter.drawText(int(x_start + 100*mm_to_px_y), int(y), f"Total Income: Rs. {stats['total_income']:.2f}")
        y += line_height * 2
        
        # Draw Table Data
        painter.setFont(font_row)
        
        for row in data:
            # Check page break
            if y > page_height - 20 * mm_to_px_y:
                printer.newPage()
                y = 10 * mm_to_px_y
                y = draw_header(y)
                painter.setFont(font_row)
            
            # Extract data
            def get_val(idx):
                try:
                    return str(row[idx]) if row[idx] is not None else ""
                except IndexError:
                    return ""
            
            # 1:ticket, 2:veh, 3:cust, 4:mat, 9:net, 13:amt, 6:date (first_wt_time)
            vals = [
                get_val(1),  # Ticket
                get_val(2),  # Vehicle
                get_val(3)[:15],  # Customer (trunc)
                get_val(4)[:15],  # Material (trunc)
                get_val(9),  # Net Wt
                get_val(13), # Amount
                get_val(6).split()[0] if get_val(6) else ""  # Date
            ]
            
            x = x_start
            for i, v in enumerate(vals):
                painter.drawText(int(x), int(y), v)
                x += col_widths_px[i]
            
            y += line_height
        
        painter.end()
        return True
