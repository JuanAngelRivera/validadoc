
import pandas as pd
from pathlib import Path


class DatasetManager:

    COLUMNS = [
        "document_id",
        "page_number",
        "c_avg",
        "m_avg",
        "y_avg",
        "k_avg",
        "ink_coverage",
        "color_coverage",
        "black_coverage",
        "non_white_ratio",
        "page_width_mm",
        "page_height_mm",
        "page_type",
        "valuation",
        "price_mxn",
        "created_at"
    ]

    def __init__(self, filepath="data/training_data.csv"):

        self.filepath = Path(filepath)
        self.filepath.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        if not self.filepath.exists():
            pd.DataFrame(
                columns=self.COLUMNS
            ).to_csv(self.filepath, index=False)

        else:
            self._migrate_csv()

    def _migrate_csv(self):

        df = pd.read_csv(self.filepath)

        for column in self.COLUMNS:
            if column not in df.columns:
                df[column] = None

        df = df[self.COLUMNS]

        df.to_csv(
            self.filepath,
            index=False
        )

    def add_record(self, record):

        df = pd.DataFrame(
            [record],
            columns=self.COLUMNS
        )

        df.to_csv(
            self.filepath,
            mode="a",
            header=False,
            index=False
        )

    def get_dataset(self):

        return pd.read_csv(self.filepath)

    def get_total_records(self):

        return len(self.get_dataset())
