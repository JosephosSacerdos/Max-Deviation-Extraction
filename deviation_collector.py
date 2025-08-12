import pandas as pd
from deviation_analyzer import DeviationAnalyzer

class DeviationCollector:
    def __init__(self):
        self.analyzer = DeviationAnalyzer()

    def collect_deviations_for_year(self, text: str, year: int) -> pd.DataFrame:
        """
        Extract AsFound and AsReturned max deviations for all ports (1 to 16) for the given year.
        Returns a DataFrame with columns: Year, Port, AsFound, AsReturned
        """
        records = []
        for port_number in range(1, 17):
            tolerance = self.analyzer.get_tolerance_for_port_as_found(text, port_number)
            max_dev_AF = self.analyzer.get_max_deviation_for_port_as_found(text, port_number)
            max_dev_AR = self.analyzer.get_max_deviation_for_port_as_returned(text, port_number)

            records.append({
                "Year": year,
                "Port": port_number,
                "AsFound": max_dev_AF,
                "AsReturned": max_dev_AR,
                "tolerance": tolerance
                })
        return pd.DataFrame(records)
