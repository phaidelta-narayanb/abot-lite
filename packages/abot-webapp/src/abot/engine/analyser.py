import pandas as pd
import logging
from src.abot.core.models import (
    ColumnAnalysisResult,
    ColumnClassification,
    QualityIssue,
)


class ColumnAnalyser:
    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def analyse_cols(self, df: pd.DataFrame) -> ColumnAnalysisResult:
        """
        for each col in df, call classify_col_types, detect_aggregation_rules and _check_data_quality
        """
        pass

    def _classify_col_types(
        self, col: pd.Series, col_name: str
    ) -> ColumnClassification:
        col_class = ColumnClassification()
        col_name_lower = col_name.lower()

        if any(
            keyword in col_name_lower
            for keyword in ["qty", "quantity", "count", "units"]
        ):
            col_class.name = col_name
            col_class.semantic_type = "quantity"
            col_class.data_type = str(col.dtype)
            col_class.aggregation_rule = "sum"
            col_class.confidence = 0.6

        elif any(
            keyword in col_name_lower for keyword in ["percent", "rate", "margin", "%"]
        ):
            col_class.name = col_name
            col_class.semantic_type = "percentage"
            col_class.data_type = str(col.dtype)
            col_class.aggregation_rule = "avg"
            col_class.confidence = 0.6

        elif any(
            keyword in col_name_lower
            for keyword in ["amount", "price", "cost", "revenue", "salary"]
        ):
            col_class.name = col_name
            col_class.semantic_type = "money"
            col_class.data_type = str(col.dtype)
            col_class.aggregation_rule = "sum"
            col_class.confidence = 0.6
        else:
            col_class.name = (col_name,)
            col_class.semantic_type = ("unknown",)
            col_class.data_type = (str(col.dtype),)
            col_class.aggregation_rule = ("none",)
            col_class.confidence = 0.1
        return col_class

    def _detect_agregation_rules(self, col: pd.series, col_name: str) -> str:
        pass

    def _check_data_quality(
        self, col: pd.Series, semantic_type: str, col_name: str
    ) -> list[QualityIssue]:
        issues = []
        pass

    def _check_missing_values(
        self, series: pd.Series, col_name: str
    ) -> list[QualityIssue]:
        pass


def _check_data_type_consistency(
    self, series: pd.Series, col_name: str
) -> list[QualityIssue]:
    pass


def _check_negative_amounts(
    self, series: pd.Series, col_name: str
) -> list[QualityIssue]:
    pass


def _check_ccy_formatting(self, series: pd.Series, col_name: str) -> list[QualityIssue]:
    pass


def _check_pct_range(self, series: pd.Series, col_name: str) -> list[QualityIssue]:
    pass


def _check_negative_qty(self, series: pd.Series, col_name: str) -> list[QualityIssue]:
    pass


def _check_ccy_in_pct(self, series: pd.Series, col_name: str) -> list[QualityIssue]:
    pass


def _check_fractional_qty(self, series: pd.Series, col_name: str) -> list[QualityIssue]:
    pass
