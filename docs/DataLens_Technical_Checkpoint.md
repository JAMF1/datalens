# DataLens --- Project Technical Checkpoint

**Document purpose:** Preserve the project's current architecture,
completed work, implementation contracts, testing conventions, and next
steps. This document is intended to help resume development consistently
and can later serve as source material for the public-facing README.

**Status:** Working project checkpoint. Update this document when a
phase is completed or an implementation contract changes.

------------------------------------------------------------------------

## 1. Project overview

DataLens is a personal data auditor. A user uploads a CSV or Excel file
and receives an overview of the dataset, profiling information, and
data-quality findings.

The intended audience is general users, not only data analysts. The
project is also a portfolio piece intended to demonstrate practical
data-analysis and Python application-development skills.

### Current MVP direction

-   Accept CSV and Excel (`.xlsx`) uploads.
-   Preview uploaded data.
-   Show dataset dimensions and column information.
-   Show descriptive statistics for numeric columns.
-   Identify missing values and exact duplicate rows.
-   Run expanded data-quality checks.
-   Present findings in a clear, understandable report.

The current Excel behavior reads the first worksheet. Multi-sheet
selection has been deferred.

## 2. Technology and architecture

### Current stack

-   Python
-   Flask
-   pandas
-   HTML, CSS, and JavaScript
-   pytest
-   openpyxl for Excel ingestion
-   RapidFuzz for string similarity

Dependency and packaging configuration is intentionally postponed until
the application is closer to completion.

### Architectural responsibilities

The intended separation of responsibilities is:

-   **Flask application:** handles HTTP requests, upload validation,
    calls the relevant application logic, and passes results to
    templates.
-   **Ingestion:** reads uploaded files and returns a pandas DataFrame.
-   **Profiling:** calculates dataset and column summaries.
-   **Data-quality modules:** perform individual checks and return
    structured detection results.
-   **Quality engine:** will coordinate the data-quality checks.
-   **Report layer:** will organize findings into a user-facing report.
-   **Templates:** display results; they should not contain the
    data-analysis logic.

Flask should not directly orchestrate every individual quality rule. The
quality engine is intended to become the coordination point for expanded
data-quality analysis.

### Repository structure

The project has been discussed with the following structure. Confirm
against the current repository before making structural changes.

``` text
datalens/
├── app.py
├── templates/
├── static/
├── src/
│   └── datalens/
│       ├── __init__.py
│       ├── ingestion.py
│       ├── profiling.py
│       ├── duplicates.py
│       └── data_quality/
│           ├── __init__.py
│           ├── models.py
│           ├── text_checks.py
│           ├── categorical_checks.py
│           ├── numerical_checks.py
│           ├── date_checks.py
│           ├── engine.py
│           └── report.py
└── tests/
```

Do not assume every planned module is already implemented. In
particular, the numerical checks, date checks, engine, and report layer
were part of the planned structure; their completion must be verified
from the repository.

------------------------------------------------------------------------

## 3. Completed work

### Phase 02 --- File ingestion

**Status: Completed and tested.**

`ingestion.py` contains:

``` python
load_data(file, file_type)
```

The function accepts filesystem paths and file-like objects, including
the uploaded file stream from Flask.

Supported formats:

-   CSV, read with `pandas.read_csv`.
-   XLSX, read with `pandas.read_excel`.

The Flask upload route validates the uploaded filename/extension and
handles controlled `ValueError` exceptions. The upload form accepts
`.csv` and `.xlsx`.

Tests covered successful ingestion and error scenarios, including empty
or unreadable CSV content and an empty/corrupt Excel case. Multi-sheet
Excel selection was deferred; the first worksheet is read by default.

### Phase 03 --- Dataset profiling

**Status: Completed and integrated with Flask.**

Implemented profiling includes:

-   Dataset overview: row count and column count.
-   Column profile: column name and data type, using column position to
    access the dtype.
-   Numeric descriptive statistics, excluding boolean columns.
-   Missing-value profile: missing count, non-missing count, column
    percentage, and dataset percentage.
-   Handling of empty datasets and zero denominators without dividing by
    zero.
-   No mutation of the original DataFrame.

The results page displays the overview, missing-value summary, column
profile, numeric statistics, data preview, and duplicate summary.

### Phase 04 --- Duplicate detection

**Status: Completed and integrated with Flask.**

`duplicates.py` contains exact row-duplicate detection.

Current rules:

-   Detect exact duplicate rows.
-   Count only additional occurrences (`keep="first"` semantics).
-   Treat matching missing values as equal according to pandas duplicate
    detection.
-   Return a summary rather than the duplicate records or their row
    indices.
-   Partial/key-based duplicates are out of scope for this phase.

The profile returns:

-   `total_rows`
-   `duplicate_count`
-   `duplicate_percentage`

The percentage is `None` for a dataset with zero rows.

### Phase 05 --- Expanded data-quality analysis

**Status: In progress.**

The standardized data-quality contracts are defined in `models.py`.

Current `models.py` types:

``` python
from typing import Any, Literal, TypedDict

class AffectedValue(TypedDict):
    value: Any
    count: int

class DetectionResult(TypedDict):
    rule_id: str
    category: str
    issue_type: str
    column: Any
    column_position: int
    detection_type: Literal["deterministic", "heuristic"]
    description: str
    recommendation: str
    affected_count: int
    affected_unit: Literal["cells", "records"]
    distinct_value_count: int
    affected_values: list[AffectedValue]

class DataQualityFinding(DetectionResult):
    issue_id: str

class DatasetQualitySummary(TypedDict):
    total_rows: int
    total_columns: int
    total_findings: int
    total_suggestions: int

class DataQualityReport(TypedDict):
    dataset_summary: DatasetQualitySummary
    deterministic_findings: list[DataQualityFinding]
    heuristic_suggestions: list[DataQualityFinding]

class DetectionRule(TypedDict):
    rule_id: str
    category: str
    issue_type: str
    detection_type: Literal["deterministic", "heuristic"]
    description: str
    recommendation: str

class CategoricalColumnProfile(TypedDict):
    column: Any
    column_position: int
    data_type: str
    unique_count: int
    non_missing_count: int
    unique_ratio: float | None
    automatic_suggestion: bool
    user_selected: bool
    is_categorical: bool
```

`TypedDict` provides static type information. It does not perform
runtime validation by itself.

------------------------------------------------------------------------

## 4. Text formatting checks

**Status: Completed and tested.**

`text_checks.py` contains five deterministic checks:

1.  Leading whitespace.
2.  Trailing whitespace.
3.  Repeated consecutive whitespace.
4.  Whitespace-only strings.
5.  Inconsistent capitalization.

Rules and behavior:

-   Only text-compatible columns are considered (`object` and pandas
    `string` dtypes).
-   Missing values and non-string values are ignored.
-   The original DataFrame is not modified.
-   Findings are grouped by column position and issue type.
-   A finding includes affected values and their occurrence counts.
-   One finding is produced per column per issue type.
-   `issue_id` is not assigned here; the report layer is responsible for
    that.

Helpers include `_is_text_column()` and
`_build_text_detection_result()`.

------------------------------------------------------------------------

## 5. Categorical consistency checks

**Status: In progress; profile generation, classification, manual
selection, and similar-spelling detection have been implemented and
tested.**

The relevant implementation currently resides in
`categorical_checks.py`.

### 5.1 Categorical column profiling

``` python
get_categorical_column_profile(
    dataframe: pd.DataFrame
) -> list[CategoricalColumnProfile]
```

This function:

-   Iterates through columns by position.
-   Considers text-compatible columns.
-   Counts actual string values, ignoring missing and non-string values.
-   Excludes whitespace-only strings from the categorical profile
    counts.
-   Calculates unique count, non-missing count, and unique ratio.
-   Sets the initial classification flags to `False`.
-   Returns profile dictionaries conforming to
    `CategoricalColumnProfile`.

Column position is retained because DataFrames can contain duplicate
column names.

### 5.2 Automatic categorical suggestions

``` python
suggest_categorical_columns(
    profiles: list[CategoricalColumnProfile],
    max_unique_ratio: float = 0.05,
    min_non_missing: int = 20
) -> list[CategoricalColumnProfile]
```

A column is automatically suggested when both conditions hold:

-   Its unique-value ratio is less than or equal to `0.05`.
-   It has at least `20` non-missing string values.

The thresholds are configurable. A `None` unique ratio does not produce
a suggestion. The function returns updated profile dictionaries and
preserves the user's selection flag.

Input validation rejects invalid threshold types and out-of-range
values.

### 5.3 Manual categorical selection

``` python
apply_categorical_selection(
    profiles: list[CategoricalColumnProfile],
    selected_positions: list[int]
) -> list[CategoricalColumnProfile]
```

Manual selection uses column positions, not column names. This supports
duplicate column names.

The returned profiles reflect the supplied selection:

-   Selected positions have `user_selected=True`.
-   Other positions have `user_selected=False`.
-   `is_categorical` is true when the column is either automatically
    suggested or manually selected.

The function returns new dictionaries rather than modifying the input
profile dictionaries.

### 5.4 Similar spelling variations

The goal is to identify pairs of distinct categorical values that may be
spelling variants. This is heuristic detection, not confirmation that
two values mean the same thing.

#### String similarity

The implementation uses RapidFuzz's normalized Levenshtein similarity:

``` python
_get_string_similarity(value_a, value_b)
```

The values are case-folded before comparison. Punctuation is retained
and accents are not normalized. Scores range from 0 to 1.

#### Candidate pair detection

``` python
find_similar_values(
    values: list[str],
    similarity_threshold: float = 0.80
) -> list[dict]
```

-   Validates that input is a list of strings.
-   Validates the threshold.
-   Removes repeated values while preserving their order.
-   Compares each distinct pair once.
-   Returns pairs whose score meets the threshold.
-   Does not modify the source data.

The current default threshold is `0.80`. Test values must meet this
threshold. For example, `Canada` / `Canad` and `Mexico` / `Mexiko`
qualify; `Mexico` / `Mexcio` does not meet the current threshold.

#### Candidate grouping

``` python
group_similar_values(similar_pairs: list[dict]) -> list[dict]
```

This function builds an undirected graph and uses depth-first search to
identify connected components.

It retains the original similarity-pair information and scores in each
group. A connected group does not mean every value is directly similar
to every other value: a chain such as A--B and B--C can connect A, B,
and C even if A--C was not a qualifying pair.

#### Building similarity findings

``` python
build_similarity_findings(
    dataframe: pd.DataFrame,
    column_profiles: list[CategoricalColumnProfile]
) -> list[DetectionResult]
```

Current behavior:

-   Skips profiles where `is_categorical` is false.
-   Retrieves the Series using `dataframe.iloc[:, column_position]`.
-   Ignores missing and non-string values.
-   Finds candidate pairs and groups them.
-   Uses `Counter` to calculate the frequency of each affected value.
-   Produces one `DetectionResult` per similarity group.
-   Uses the `CATEGORY-SIMILARITY-001` rule.
-   Classifies the result as heuristic.
-   Does not modify the original DataFrame.

Multiple independent similarity groups in one column produce multiple
findings. Each finding carries the column label and position.

### 5.5 Categorical similarity integration tests

**Status: 9 tests passing at the latest checkpoint.**

The tests are in `tests/test_similarity_findings.py`.

They cover:

1.  Similar values in an object dtype column.
2.  Similar values in a pandas string dtype column.
3.  Ignoring missing and non-string values.
4.  Skipping columns not classified as categorical.
5.  Returning no findings when no similar values exist.
6.  Producing separate findings for multiple similarity groups.
7.  Handling duplicate column names by position.
8.  Preserving the original DataFrame.
9.  Verifying positional access rather than name-based access.

The tests use the real profile-generation and selection functions
through a small helper:

``` python
def get_selected_profiles(dataframe, selected_positions):
    profiles = get_categorical_column_profile(dataframe)

    return apply_categorical_selection(
        profiles,
        selected_positions
    )
```

This is important: tests should exercise the existing profile pipeline
rather than manually manufacture `CategoricalColumnProfile` dictionaries
when the real functions are available.

Run the tests with:

``` bash
pytest tests/test_similarity_findings.py -v
```

The latest reported result was **9 passed** after removing an artificial
test that deliberately corrupted the profile's column name. The
duplicate-column test is the realistic test for positional handling.

------------------------------------------------------------------------

## 6. Important implementation and testing conventions

Keep these conventions consistent as development continues:

-   Use the actual project functions when writing integration tests.
-   Do not manually construct profile dictionaries if the
    profile-generation functions can produce them.
-   Use column positions when accessing DataFrame columns, because
    column names are not guaranteed to be unique.
-   Keep data-quality checks independent of Flask.
-   Do not mutate the user's DataFrame during analysis.
-   Distinguish deterministic findings from heuristic suggestions.
-   A similarity match is a candidate for review, not an automatic data
    correction.
-   Preserve original values and frequencies in findings.
-   Test realistic user data and meaningful failure scenarios.
-   Do not add tests solely to increase the test count.
-   When a test fails, inspect the traceback and the current
    implementation before changing working code.
-   Clearly distinguish completed implementation from planned work.

------------------------------------------------------------------------

## 7. Current project status and next steps

### Completed

-   [x] CSV and XLSX ingestion.
-   [x] Dataset overview.
-   [x] Column profiling.
-   [x] Numeric descriptive statistics.
-   [x] Missing-value profiling.
-   [x] Exact duplicate-row detection.
-   [x] Text formatting checks.
-   [x] Categorical column profiling.
-   [x] Automatic categorical suggestions.
-   [x] Manual categorical selection.
-   [x] Similar spelling candidate detection.
-   [x] Similarity grouping.
-   [x] Similarity finding generation.
-   [x] Similarity finding integration tests.

### Remaining work in Phase 05

The planned module structure includes:

-   `numerical_checks.py`
-   `date_checks.py`
-   `engine.py`
-   `report.py`

Their current implementation status should be checked before starting
work. Do not assume they are empty or complete based only on this
checkpoint.

A sensible continuation is to verify the current categorical
implementation and its tests, then proceed to the next uncompleted
data-quality category. After individual checks are implemented,
integrate them through the quality engine and then organize their
results through the report layer.

### Before beginning the next phase

1.  Inspect the current repository and confirm the state of the modules
    listed above.
2.  Confirm the complete test suite passes, not just the latest
    similarity test file.
3.  Identify the next uncompleted module and define its input/output
    contract.
4.  Implement and test that module independently.
5.  Integrate it through the engine only when its individual behavior is
    established.

------------------------------------------------------------------------

## 8. README material to develop later

This checkpoint is primarily a development document, not the final
public README.

The eventual README should be shorter and user-facing. It can draw from
these sections:

-   **Project description:** What DataLens does and who it is for.
-   **Features:** Supported uploads, profiling, missing values,
    duplicates, and quality checks.
-   **Technology stack:** Python, Flask, pandas, and other confirmed
    dependencies.
-   **Screenshots:** Upload page and analysis results.
-   **Installation:** Environment setup and dependency installation,
    once finalized.
-   **Usage:** How to upload a file and interpret the report.
-   **Project structure:** A concise overview of the major modules.
-   **Limitations:** Supported file types, first-worksheet Excel
    behavior, and any other confirmed MVP limitations.
-   **Roadmap:** Features that are planned but not yet implemented.

Do not describe planned features as completed features in the README.

------------------------------------------------------------------------

## 9. How to use this checkpoint when resuming work

At the start of a future development session, provide this document and
the current source files relevant to the task.

Treat the source code and passing tests as the authority for current
implementation. Treat this document as the project map and historical
summary. If the code disagrees with this document, inspect the
discrepancy and update the checkpoint rather than assuming the document
is correct.

When updating this document, record:

-   What was implemented.
-   Which files changed.
-   The public function signatures and their contracts.
-   Important design decisions.
-   Tests added and their latest results.
-   Known limitations and the next concrete task.
