# deviation_analyzer.py
import pandas as pd
import re
from typing import Optional
from ocr_processor import OCRProcessor
class DeviationAnalyzer:
    
    def __init__(self):
        pass
    import re

class DeviationAnalyzer:
    def __init__(self):
        pass

    def get_tolerance_for_port_as_found(self, text: str, port_number: int) -> float | None:
        """
        Extract the tolerance value for a given port from OCR text.

        Args:
            text (str): OCR-extracted text from the PDF.
            port_number (int): The port number (1-16).

        Returns:
            float | None: The tolerance value if found, else None.
        """
        # Regex to locate the specific port block
        # Example match: PSIModule-AsFound-Port06
        port_pattern = rf"PSIModule-AsFound-Port0*{port_number}\b.*?(?=(PSIModule-AsFound-Port|PSIModule-AsReturned-Port|ENDOFCERTIFICATE|$))"

        match = re.search(port_pattern, text, re.S)
        if not match:
            return None

        port_block = match.group(0)


        # Fallback: directly look for the first float in the tolerance column position
        # In your sample, it's always the 4th value per line
        for line in port_block.splitlines():
            parts = line.strip().split()
            if len(parts) >= 4:
                try:
                    return float(parts[3])
                except ValueError:
                    continue

        return None




    def get_tolerance(self, text: str, port_number: int) -> Optional[float]:
        pattern = rf"PSIModule-AsFound-Port0*{port_number}.*?(?=(ENDOFCERTIFICATE|PSIModule-AsFound-Port|Page\d+of\d+|$))"
        match = re.search(pattern, text, flags=re.DOTALL)
        if not match:
            return None
        port_block = match.group(0)
        data_lines = [
            line for line in port_block.splitlines()
            if re.match(r"^[\s\-0-9.]+(P|UR|F|Pp)$", line.strip())  # Lines ending with "P, UR, or F"
        ]
        first_line = data_lines[0].split()
        return float(first_line[3]) if len(first_line) > 4 else None


    def get_max_deviation_for_port_as_found(self, text: str, port_number: int) -> Optional[float]:
        # Step 1: Find the section for the given port
        pattern = rf"PSIModule-AsFound-Port0*{port_number}.*?(?=(ENDOFCERTIFICATE|PSIModule-AsFound-Port|Page\d+of\d+|$))"
        match = re.search(pattern, text, flags=re.DOTALL)

        if not match:
            print(f"Port {port_number} As found not found.")
            return None
        
        port_block = match.group(0)

        # Step 2: Extract lines that look like rows of values
        data_lines = [
            line for line in port_block.splitlines()
            if re.match(r"^[\s\-0-9.]+(P|UR|F|Pp)$", line.strip())  # Lines ending with "P, UR, or F"
        ]

        # Step 3: Extract the third column (Deviation) and compute max
        deviations = []
        ocr = OCRProcessor()
        for line in data_lines:
            parts = line.strip().split()
            if len(parts) >= 3:
                try:
                    parts[2] = ocr.add_dot_after_first_zero(parts[2])
                    print(parts[2])
                    deviation = float(parts[2])
                    #cleaned_deviation = ocr.clean_ocr_text(deviation)
                    deviations.append(float(deviation))
                except ValueError:
                    continue  # Skip invalid floats

        if not deviations:
            print(f"No AsFound deviations found for Port {port_number}.")
            return None
        #print(deviations)
        return max(deviations, key=abs)
    
    def get_max_deviation_for_port_as_returned(self, text: str, port_number: int) -> Optional[float]:
        # Step 1: Find the section for the given port
        pattern = rf"AsRe\w*-Port0*{port_number}(?!\d).*?(?=(ENDOFCERTIFICATE|PS\w*-AsRe\w*-Port|Page\d+of\d+|$))"
        match = re.search(pattern, text, flags=re.DOTALL)

        if not match:
            print(f"Port {port_number} As returned not found.")
            return None
        
        port_block = match.group(0)

        # Step 2: Extract lines that look like rows of values
        data_lines = [
            line for line in port_block.splitlines()
            if re.match(r"^[\s\-0-9.]+(P|UR|F|Pp)$", line.strip())  # Lines ending with "P, UR, or F"
        ]

        # Step 3: Extract the third column (Deviation) and compute max
        deviations = []
        ocr = OCRProcessor()
        for line in data_lines:
            parts = line.strip().split()
            if len(parts) >= 3:
                try:
                    parts[2] = ocr.add_dot_after_first_zero(parts[2])
                    print(parts[2])
                    deviation = float(parts[2])
                    #cleaned_deviation = ocr.clean_ocr_text(deviation)
                    deviations.append(float(deviation))
                except ValueError:
                    continue  # Skip invalid floats

        if not deviations:
            print(f"No AsReturned deviations found for Port {port_number}.")
            return None
        #print(deviations)
        return max(deviations, key=abs)
    
    def interactive_port_check(self, text: str):

        """Ask for ports repeatedly, print their deviation, until 'OK' is typed."""
        while True:
            user_input = input("Enter the port number (or type OK to quit): ").strip()

            if user_input.lower() == "ok":
                print("Exiting...")
                break

            try:
                port_number = int(user_input)
            except ValueError:
                print("Please enter a valid number.")
                continue

            max_dev_AF = self.get_max_deviation_for_port_as_found(text, port_number)
            max_dev_AR = self.get_max_deviation_for_port_as_returned(text, port_number)

            if max_dev_AF is None:
                print(f"No AsFound deviation found for port {port_number}.")
            else:
                formatted_af = f"{max_dev_AF}".rstrip('0').rstrip('.')
                print(f"Port {port_number} As Found → {formatted_af}")

            if max_dev_AR is None:
                print(f"No AsReturned deviation found for port {port_number}.")
            else:
                formatted_ar = f"{max_dev_AR}".rstrip('0').rstrip('.')
                print(f"Port {port_number} As Returned → {formatted_ar}")
