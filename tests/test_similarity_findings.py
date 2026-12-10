import pandas as pd

from datalens.data_quality.categorical_checks import (
    get_categorical_column_profile,
    apply_categorical_selection,
    build_similarity_findings
)


def get_selected_profiles(dataframe, selected_positions):
    profiles = get_categorical_column_profile(dataframe)

    return apply_categorical_selection(
        profiles,
        selected_positions
    )


# 1. Detect similar values in an object dtype column

def test_detects_similar_values_in_object_column():
    dataframe = pd.DataFrame({
        "country": ["Canada", "Canad"]
    })

    profiles = get_selected_profiles(dataframe, [0])

    findings = build_similarity_findings(dataframe, profiles)

    assert len(findings) == 1
    assert findings[0]["column"] == "country"
    assert findings[0]["column_position"] == 0
    assert findings[0]["detection_type"] == "heuristic"


# 2. Detect similar values in a pandas string dtype column

def test_detects_similar_values_in_string_dtype_column():
    dataframe = pd.DataFrame({
        "country": pd.Series(["Mexico", "Mexiko"], dtype="string")
    })

    profiles = get_selected_profiles(dataframe, [0])

    findings = build_similarity_findings(dataframe, profiles)

    assert len(findings) == 1
    assert findings[0]["column"] == "country"


# 3. Ignore missing and non-string values

def test_ignores_missing_and_non_string_values():
    dataframe = pd.DataFrame({
        "country": ["Canada", "Canad", None, 123, float("nan")]
    })

    profiles = get_selected_profiles(dataframe, [0])

    findings = build_similarity_findings(dataframe, profiles)

    assert len(findings) == 1
    assert findings[0]["affected_count"] == 2
    assert findings[0]["distinct_value_count"] == 2


# 4. Skip columns that are not classified as categorical

def test_skips_non_categorical_columns():
    dataframe = pd.DataFrame({
        "country": ["Canada", "Canad"]
    })

    profiles = get_categorical_column_profile(dataframe)

    findings = build_similarity_findings(dataframe, profiles)

    assert findings == []


# 5. Return an empty list when no similar values exist

def test_returns_empty_list_when_no_similar_values_exist():
    dataframe = pd.DataFrame({
        "country": ["Mexico", "Canada", "Japan"]
    })

    profiles = get_selected_profiles(dataframe, [0])

    findings = build_similarity_findings(dataframe, profiles)

    assert findings == []


# 6. Create separate findings for multiple similarity groups

def test_multiple_similarity_groups_create_separate_findings():
    dataframe = pd.DataFrame({
        "country": [
            "Canada", "Canad",
            "Mexico", "Mexiko",
            "Japan"
        ]
    })

    profiles = get_selected_profiles(dataframe, [0])

    findings = build_similarity_findings(dataframe, profiles)

    assert len(findings) == 2
    assert all(
        finding["column"] == "country"
        for finding in findings
    )


# 7. Handle duplicate column names using column positions

def test_duplicate_column_names_are_handled_by_position():
    dataframe = pd.DataFrame(
        [
            ["Canada", "Mexico"],
            ["Canad", "Mexiko"]
        ],
        columns=["location", "location"]
    )

    profiles = get_selected_profiles(dataframe, [0, 1])

    findings = build_similarity_findings(dataframe, profiles)

    assert len(findings) == 2
    assert {finding["column_position"] for finding in findings} == {0, 1}


# 8. Do not modify the original DataFrame

def test_does_not_modify_dataframe():
    dataframe = pd.DataFrame({
        "country": ["Canada", "Canad", "Mexico"]
    })

    original_dataframe = dataframe.copy(deep=True)

    profiles = get_selected_profiles(dataframe, [0])

    build_similarity_findings(dataframe, profiles)

    pd.testing.assert_frame_equal(dataframe, original_dataframe)
