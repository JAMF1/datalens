import pandas as pd
import pytest

from datalens.data_quality.numerical_checks import (
    get_numerical_column_profile,
)


def test_identifies_integer_and_float_columns():
    dataframe = pd.DataFrame({
        "Age": [25, 30, 35],
        "Salary": [25000.50, 30000.75, 35000.00],
        "Name": ["Ana", "Luis", "Carlos"],
    })

    result = get_numerical_column_profile(dataframe)

    assert len(result) == 2
    assert result[0]["column"] == "Age"
    assert result[0]["column_position"] == 0
    assert result[1]["column"] == "Salary"
    assert result[1]["column_position"] == 1


def test_excludes_boolean_columns():
    dataframe = pd.DataFrame({
        "Age": [25, 30, 35],
        "Active": [True, False, True],
    })

    result = get_numerical_column_profile(dataframe)

    assert len(result) == 1
    assert result[0]["column"] == "Age"


def test_excludes_text_and_datetime_columns():
    dataframe = pd.DataFrame({
        "Name": ["Ana", "Luis"],
        "Date": pd.to_datetime(["2026-01-01", "2026-01-02"]),
    })

    result = get_numerical_column_profile(dataframe)

    assert result == []


def test_handles_duplicate_column_names():
    dataframe = pd.DataFrame(
        [[25, 50000], [30, 60000]],
        columns=["Age", "Age"],
    )

    result = get_numerical_column_profile(dataframe)

    assert len(result) == 2
    assert result[0]["column"] == "Age"
    assert result[0]["column_position"] == 0
    assert result[1]["column"] == "Age"
    assert result[1]["column_position"] == 1


def test_identifies_numeric_columns_in_empty_dataframe():
    dataframe = pd.DataFrame({
        "Age": pd.Series(dtype="int64"),
        "Salary": pd.Series(dtype="float64"),
        "Name": pd.Series(dtype="object"),
    })

    result = get_numerical_column_profile(dataframe)

    assert len(result) == 2
    assert result[0]["column"] == "Age"
    assert result[1]["column"] == "Salary"


def test_returns_empty_list_when_no_numeric_columns():
    dataframe = pd.DataFrame({
        "Name": ["Ana", "Luis"],
        "Active": [True, False],
    })

    result = get_numerical_column_profile(dataframe)

    assert result == []


def test_preserves_original_dataframe():
    dataframe = pd.DataFrame({
        "Age": [25, 30],
        "Salary": [25000.50, 30000.75],
        "Active": [True, False],
    })

    original = dataframe.copy(deep=True)

    get_numerical_column_profile(dataframe)

    pd.testing.assert_frame_equal(dataframe, original)


def test_preserves_column_dtype_information():
    dataframe = pd.DataFrame({
        "Age": pd.Series([25, 30], dtype="int64"),
        "Salary": pd.Series([25000.5, 30000.5], dtype="float64"),
    })

    result = get_numerical_column_profile(dataframe)

    assert result[0]["data_type"] == "int64"
    assert result[1]["data_type"] == "float64"
