# main.py
from deviation_analyzer import DeviationAnalyzer
from ocr_processor import OCRProcessor
from deviation_collector import DeviationCollector
import pandas as pd
from excel_handler import ExcelHandler
import os
import sys

# def setup_tool_paths():
#     """
#     Ensures all required executable folders are in the PATH for this session.
#     Works even if running from a USB or a folder on another PC.
#     """

#     # Detect the folder where your program is running
#     base_dir = getattr(sys, '_MEIPASS', os.path.abspath(os.path.dirname(__file__)))

#     # List of tool folders you want to add to PATH
#     tool_paths = [
#         os.path.join(base_dir, "tools", "poppler", "bin"),     # Poppler
#         os.path.join(base_dir, "tools", "tesseract", "bin"),   # Tesseract OCR
#         os.path.join(base_dir, "tools", "ffmpeg", "bin"),      # FFmpeg
#     ]

#     # Add each path if it exists
#     for path in tool_paths:
#         if os.path.exists(path) and path not in os.environ["PATH"]:
#             os.environ["PATH"] = path + os.pathsep + os.environ["PATH"]



# # Run this before using any tool that needs PATH
# setup_tool_paths()

# Initialize the processor
ocr = OCRProcessor()
df_all = pd.DataFrame()
break_flag = False
while True:
# Path to PDF file
    pdf_path = input("Enter the full path to your PDF(Enter Done to generate file): ").strip().strip('"').strip("'")
    #year of pdf report
    if pdf_path.lower() == "done":
        break
    while True:
        year_input = input("Enter the year for this file: ").strip()
        if year_input.isdigit():
            year = int(year_input)
            break
        else:
            print("Please enter a valid year (e.g., 2021).")

    # Extract text from PDF
    print("Processing PDF...Please wait.")
    text = ocr.extract_text_from_pdf(pdf_path)
    print(text)
    # Save result
    with open("temp/raw_text.txt", "w", encoding="utf-8") as f:
        f.write(text)


    # Assuming 'text' already contains the extracted certificate text
    collector = DeviationCollector()
    df = collector.collect_deviations_for_year(text,year)
    df_all = pd.concat([df_all, df], ignore_index=True)


excel_path = input("Enter the path to save the Excel file: ").strip().strip('"').strip("'")
excel_handler = ExcelHandler(excel_path)
cleaned_df = excel_handler.clean_dataframe(df_all)
excel_handler.write_data(cleaned_df)
# excel_handler.create_charts(cleaned_df)
print(f"Data successfully written to {excel_path}")

input("Press Enter to exit...")
    

