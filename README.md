# Weighbridge Desktop Application

A complete offline desktop application for Weighbridge Management, built with Python and PyQt6.

## Features

- **User Roles**: Admin (Full Access) and Operator (Limited Access).
- **Weighing Operations**: 
  - First Weight (Gross) -> Second Weight (Tare) -> Net Weight.
  - Single Entry (Direct Net Weight).
  - Live Weight Display via COM Port.
- **Ticket Printing**: Generates PDF tickets automatically.
- **Master Data**: Manage Customers, Vehicles, and Materials.
- **Reports**: View and export weighment history.
- **Settings**: Configure COM Port, Company Name, and Database Backup.

## Requirements

- Windows OS
- Python 3.8+

## Installation

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Run the Application**:
    ```bash
    python main.py
    ```

3.  **Build Executable**:
    ```bash
    pyinstaller build.spec
    ```
    The executable will be in the `dist/WeighbridgeApp` folder.

## Usage

### Login
- **Default Admin**: 
  - Username: `admin`
  - Password: `admin` (Change this in production!)

### Weighing
1.  Connect the Weighbridge Indicator to the COM port.
2.  Go to **Settings** to configure the Port and Baud Rate.
3.  On the **Weighing** screen, select the vehicle and customer.
4.  Click **Capture Weight** to record the weight.

### Printing
- Tickets are generated as PDFs in the `tickets/` folder.
- They are automatically opened/printed upon completion.

## Project Structure

- `main.py`: Entry point.
- `database/`: SQLite database manager and models.
- `ui/`: PyQt6 widgets and windows.
- `hardware/`: Serial port communication.
- `utils/`: PDF generation and helpers.
