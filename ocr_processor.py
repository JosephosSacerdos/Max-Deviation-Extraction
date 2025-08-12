# ocr_processor.py

from pdf2image import convert_from_path
import pytesseract
import re

class OCRProcessor:
    def __init__(self):
        pass
    import re  
    
    def add_dot_after_first_zero(self, num_str: str) -> str:
    # If there's already a dot, don't change it
        if '.' in num_str:
            return num_str
    # Insert a dot after the first zero
        if '-' in num_str:
                return '-0.' + num_str[1:]
        else:
                return '0.' + num_str[1:]
    
    def clean_ocr_text(self, text: str) -> str:

        text = re.sub(r'0\s0{3,}(\d+)', r'0.000\1', text)
        # Replace ~ before numbers with minus (e.g. ~0.00015 → -0.00015)
        text = re.sub(r'~(?=\d)', '-', text)
        
        return text

    def extract_text_from_pdf(self, pdf_path: str) -> str:
        try:
            images = convert_from_path(pdf_path, dpi=450)
            if len(images) <= 1:
                raise ValueError("PDF does not have more than one page.")

            all_text = ""

            for i, image in enumerate(images[1:], start=1):  # skip first page
                output_path = f'temp/temp_image_page_{i}.jpg'
                image.save(output_path)

                text = pytesseract.image_to_string(
                    image,
                    config='--oem 1 -c tessedit_char_whitelist=abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-~ '
                )
                cleaned_text = self.clean_ocr_text(text)
                all_text += f"\n\n--- Page {i} ---\n{cleaned_text}"

            return all_text
        
        except Exception as e:
            print(f"Error during OCR processing: {e}")
            return ""

