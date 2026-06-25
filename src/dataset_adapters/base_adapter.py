from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd


STANDARD_EVENT_SCHEMA = [
    "timestamp",
    "src_ip",
    "dst_ip",
    "user",
    "host",
    "event_type",
    "action",
    "label",
    "attack_type",
]


class BaseDatasetAdapter(ABC):
    @property
    @abstractmethod
    def required_columns(self) -> list[str]:
        """Raw columns required by the adapter before transformation."""

    def load(self, input_path: str | Path) -> pd.DataFrame:
        return pd.read_csv(input_path)

    def validate_raw_columns(self, df: pd.DataFrame) -> None:
        missing = [column for column in self.required_columns if column not in df.columns]
        if missing:
            raise ValueError(f"Missing required raw columns: {missing}")

    @abstractmethod
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Transform raw data into the standard Cyber TGNN AI event schema."""

    def validate_standard_schema(self, df: pd.DataFrame) -> None:
        missing = [column for column in STANDARD_EVENT_SCHEMA if column not in df.columns]
        if missing:
            raise ValueError(f"Adapter output is missing standard columns: {missing}")

    def save(self, df: pd.DataFrame, output_path: str | Path) -> None:
        self.validate_standard_schema(df)
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        df[STANDARD_EVENT_SCHEMA].to_csv(output_path, index=False)

    def run(self, input_path: str | Path, output_path: str | Path) -> pd.DataFrame:
        raw_df = self.load(input_path)
        self.validate_raw_columns(raw_df)
        adapted_df = self.transform(raw_df)
        self.validate_standard_schema(adapted_df)
        self.save(adapted_df, output_path)
        return adapted_df
