import pandas as pd
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from src.abot.config import settings
from src.abot.core.exceptions import FileProcessingError


class FileParser:
    """Handles parsing of uploaded Excel/CSV files into pandas DataFrames"""

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def parse_file(self, file_path: Path) -> Dict[str, Any]:
        try:
            file_type = self._detect_file_type(file_path)

            result = dict()
            if file_type == "excel":
                df = self._parse_excel(file_path)
            elif file_type == "csv":
                df = self._parse_csv(file_path)
            else:
                raise FileProcessingError(f"No parser for file type: {file_type}")

            self.logger.info(
                "Successfully parse %s rows, %s cols", len(df), len(df.columns)
            )

            return {
                "dataframe": df,
                "success": True,
                "rows": len(df),
                "columns": len(df.columns),
                "column_names": list(df.columns),
            }
        except FileProcessingError as e:
            self.logger.error("Could not parse file, error: %s", str(e))
            raise FileProcessingError(f"Error in processing file - {str(e)}")

    def _detect_file_type(self, file_path: Path) -> str:
        """Detect if file is Excel or CSV based on extension"""
        file_type = file_path.suffix.lower()

        if file_type not in settings.allowed_extensions:
            self.logger.warning("%s file type is not supported", file_type)
            raise FileProcessingError(f"{file_type} not supported!")
        else:
            if file_type in [".xlsx", ".xls"]:
                return "excel"
            if file_type == ".csv":
                return "csv"

    def _validate_dataframe(self, df: pd.DataFrame) -> bool:
        valid = False
        if (
            not df is None
            and df.shape[0] > 1
            and df.shape[1] >= 1
            and not df.isna().all().all()
        ):
            valid = True
        else:
            valid = False
        return valid

    def _parse_excel(self, file_path: Path) -> pd.DataFrame:
        strategies = [
            lambda: pd.read_excel(file_path),
            lambda: pd.read_excel(file_path, header=1),
            lambda: pd.read_excel(file_path, header=2),
        ]

        for i, strat in enumerate(strategies):
            try:
                df = strat()
                if self._validate_dataframe(df):
                    return df
            except Exception as e:
                self.logger.warning("Strategy %s, failed: %s", i + 1, str(e))
                continue

        raise FileProcessingError("Could not parse excel file!")

    def _parse_csv(self, file_path: Path) -> pd.DataFrame:
        strategies = [
            lambda: pd.read_csv(file_path),
            lambda: pd.read_csv(file_path, header=1),
            lambda: pd.read_csv(file_path, header=2),
        ]

        for i, strat in enumerate(strategies):
            try:
                df = strat()
                if self._validate_dataframe(df):
                    return df
            except Exception as e:
                self.logger.warning("Strategy %s, failed: %s", i + 1, str(e))
                continue

        raise FileProcessingError("Could not parse csv file!")
