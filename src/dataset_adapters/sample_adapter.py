import pandas as pd

from .base_adapter import BaseDatasetAdapter, STANDARD_EVENT_SCHEMA


class SampleLogAdapter(BaseDatasetAdapter):
    @property
    def required_columns(self) -> list[str]:
        return STANDARD_EVENT_SCHEMA

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        self.validate_raw_columns(df)
        return df[STANDARD_EVENT_SCHEMA].copy()
