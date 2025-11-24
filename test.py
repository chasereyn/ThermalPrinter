'''
Test script for printer functionality
Chase Reynolds
2025-11-09
'''

import os
from datetime import datetime
from src.utils import get_printer

WIDTH = 48


def print_test():
    """
    Print a test message to the thermal printer.
    
    Returns:
        dict: Status information about the test print
    """
    printer = get_printer()
    
    # Determine printer type and details
    raspberry_pi = os.getenv('RASPBERRY_PI', 'false').lower()
    is_pi = raspberry_pi in ['true', '1', 'yes']
    
    if is_pi:
        connection_type = "Usb"
        printer_info = "Usb(0x0fe6, 0x811e)"
    else:
        connection_type = "Win32Raw"
        printer_info = "RONGTA 80mm Series Printer"
    
    # Header
    printer.text("PRINTER TEST\n")
    printer.text("=" * WIDTH + "\n")
    
    # Connection info
    printer.set(align='left')
    printer.text(f"Connection: {connection_type}\n")
    printer.text(f"Printer: {printer_info}\n")
    printer.text(f"Width: {WIDTH} characters\n")
    printer.text("\n")
    
    # Date and time
    now = datetime.now()
    printer.text(f"Date: {now.strftime('%Y-%m-%d')}\n")
    printer.text(f"Time: {now.strftime('%H:%M:%S')}\n")
    printer.text("=" * WIDTH + "\n")
    
    # Footer
    printer.set(align='center')
    printer.text("\nTest completed successfully!\n")
    printer.text("\n" * 2)
    
    printer.set(align='left')
    printer.cut()
    printer.close()
    
    return {
        "status": "success",
        "timestamp": now.isoformat(),
        "printer": printer_info,
        "connection": connection_type
    }


if __name__ == "__main__":
    result = print_test()
    print(f"Test print completed: {result['status']}")
    print(f"Timestamp: {result['timestamp']}")

