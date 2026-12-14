from datalens.data_quality.models import NumericalColumnProfile, DetectionResult, DetectionRule, AffectedValue
from pandas.api.types import is_any_real_numeric_dtype
import pandas as pd
import numpy as np

INFINITE_VALUES_RULE: DetectionRule = {
    "rule_id": "NUM-INFINITY-001",
    "category": "numerical",
    "issue_type": "infinite_values",
    "detection_type": "deterministic",
    "description": "Cells containing positive or negative infinity values detected.",
    "recommendation": "Review the identified values or replace them with appropiate finite values."
    }

def _build_text_detection_results(column: pd.Series, column_position: int, rule: DetectionRule) -> DetectionResult:
    counts = Counter(affected_values)
    affected_value_details: list[AffectedValue] = [
        {"value": value, "count": count} 
        for value, count in counts.items()
        ]
    affected_count = sum(counts.values())
    distinct_value_count = len(counts)

    detection_results = DetectionResult(
        rule_id=rule["rule_id"],
        category=rule["category"],
        issue_type=rule["issue_type"],
        column=column.name,
        column_position=column_position,
        detection_type=rule["detection_type"],
        description=rule["description"],
        recommendation=rule["recommendation"],
        affected_count=affected_count,
        affected_unit="cells",
        distinct_value_count=distinct_value_count,
        affected_values=affected_value_details)
    return detection_results


def _is_numerical_column(column:pd.Series) -> bool:
    return (is_any_real_numeric_dtype(column.dtype))

def get_numerical_column_profile(dataframe: pd.DataFrame) ->list[NumericalColumnProfile]:
    numerical_profile = []

    for position in range(len(dataframe.columns)):
        column = dataframe.iloc[:, position]

        if not _is_numerical_column(column):
            continue

        column_profile = NumericalColumnProfile(
            column=column.name, 
            column_position=position,
            data_type=str(column.dtype)
        )

        numerical_profile.append(column_profile)

    return numerical_profile

def detect_infinite_values(dataframe: pd.DataFrame, column_profiles: list[NumericalColumnProfile]) -> list[DetectionResult]:
    findings = []

    for column_profile in column_profiles:
        affected_values = {}
        series = dataframe.iloc[:, column_profile['column_position']]

        value_counts = series.value_counts()
        column_values = series.dropna().to_numpy()

        positive_infinity_values = np.isposinf(column_values)
        negative_infinity_values = np.isneginf(column_values)

        sum_of_positive_values = positive_infinity_values.sum()
        sum_of_positive_values = negative_infinity_values.sum()

        if sum_of_positive_values > 0:
            affected_values{}




    return findings
        