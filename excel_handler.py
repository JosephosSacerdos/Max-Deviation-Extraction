import pandas as pd
import openpyxl
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.chart import LineChart, Reference
from openpyxl.styles import Font

class ExcelHandler:
    def __init__(self, file_path: str):
        self.file_path = file_path

    def clean_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """Fill missing AsReturned values with AsFound and return cleaned DataFrame."""
        df = df.copy()
        df["AsReturned"] = df.apply(
            lambda row: row["AsFound"] if pd.isna(row["AsReturned"]) else row["AsReturned"], axis=1
        )
        return df


    def write_data(self, df: pd.DataFrame):
        try:
                # Load existing workbook with openpyxl
                book = openpyxl.load_workbook(self.file_path)
                writer = pd.ExcelWriter(self.file_path, engine='openpyxl', mode='a')
                
                # Check if sheet exists, remove it if yes (pandas < 1.4.0 does not support if_sheet_exists)
                if "Deviation Data" in book.sheetnames:
                        std = book["Deviation Data"]
                        book.remove(std)
                        book.save(self.file_path)
                
                # Now write dataframe to the workbook
                with pd.ExcelWriter(self.file_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
                        df.to_excel(writer, sheet_name='Data', index=False)
        except FileNotFoundError:
                # File does not exist, create new
                with pd.ExcelWriter(self.file_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
                        df.to_excel(writer, sheet_name='Data', index=False)
                

    

    def create_charts(self, df: pd.DataFrame):
        """Create charts in a new sheet 'Deviation Charts' showing deviations and tolerance per port."""
        book = openpyxl.load_workbook(self.file_path)

        # Remove the sheet if it exists already to replace it
        if "Deviation Charts" in book.sheetnames:
            std = book["Deviation Charts"]
            book.remove(std)

        ws = book.create_sheet("Deviation Charts")

        # Group data by port for plotting
        ports = df["Port"].unique()
        years = sorted(df["Year"].unique())

        # Write headers for chart legend
        ws.append(["Year"] + [f"Port {p} AsFound" for p in ports] + [f"Port {p} AsReturned" for p in ports] + [f"Port {p} Tolerance" for p in ports])

        # Prepare rows for each year: year, then AF, AR, tolerance for each port
        for year in years:
            row = [year]
            for p in ports:
                af = df.loc[(df["Year"] == year) & (df["Port"] == p), "AsFound"].values
                row.append(af[0] if len(af) > 0 else None)
            for p in ports:
                ar = df.loc[(df["Year"] == year) & (df["Port"] == p), "AsReturned"].values
                row.append(ar[0] if len(ar) > 0 else None)
            for p in ports:
                tol = df.loc[(df["Year"] == year) & (df["Port"] == p), "tolerance"].values
                row.append(tol[0] if len(tol) > 0 else None)
            ws.append(row)

        # Create line charts for each port, with AF, AR, tolerance series
        chart_start_col = 2  # AF series start column
        for i, port in enumerate(ports):
            chart = LineChart()
            chart.title = f"Port {port} Deviation and Tolerance Over Years"
            chart.y_axis.title = "Deviation"
            chart.x_axis.title = "Year"

            # Rows start at 2 (1-based in openpyxl), header is row 1
            min_row = 2
            max_row = 1 + len(years)

            # AF series column
            af_col = chart_start_col + i
            # AR series column
            ar_col = chart_start_col + len(ports) + i
            # Tolerance series column
            tol_col = chart_start_col + 2 * len(ports) + i

            data_af = Reference(ws, min_col=af_col, min_row=min_row - 1, max_row=max_row)
            data_ar = Reference(ws, min_col=ar_col, min_row=min_row - 1, max_row=max_row)
            data_tol = Reference(ws, min_col=tol_col, min_row=min_row - 1, max_row=max_row)

            cats = Reference(ws, min_col=1, min_row=min_row, max_row=max_row)  # Years column

            # Add series, set titles from header row
            chart.add_data(data_af, titles_from_data=True)
            chart.add_data(data_ar, titles_from_data=True)
            chart.add_data(data_tol, titles_from_data=True)
            chart.set_categories(cats)

            # Position chart (e.g., 15 rows * i down)
            chart.anchor = f"A{2 + i * 15}"

            ws.add_chart(chart)

        book.save(self.file_path)
