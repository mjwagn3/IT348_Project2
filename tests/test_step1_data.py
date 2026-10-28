"""Step 1 tests: Prepare the Data.

Derived from ASSIGNMENT.md, AGENTS.md and the "How it will be tested" list of
the Step 1 section in PLAN.md. Synthetic tests use tmp_path; the real-data
tests use input_data/ and the verified counts from AGENTS.md (skipped only if
input_data/ is missing).
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src import config
from src.data_loading import (
    check_columns_identical,
    drop_first_column,
    get_feature_columns,
    list_data_files,
    load_dataset,
    load_file,
    parse_file_name,
    summarize_dataset,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REAL_DATA_DIR = PROJECT_ROOT / "input_data"
META = ("label", "year", "source_file")

# Verified numbers from AGENTS.md (they override the 1,500 rows in ASSIGNMENT.md).
EXPECTED_ROWS_PER_FILE = {
    2014: 9000, 2015: 9000, 2016: 9000, 2017: 9000, 2018: 9000,
    2019: 1500, 2020: 1500, 2021: 1500,
}
EXPECTED_TOTAL_ROWS = 99_000
EXPECTED_N_FEATURES = 1848
EXPECTED_COLUMNS_IN_FILE = 1849


# ---------------------------------------------------------------------------
# Helpers for synthetic data
# ---------------------------------------------------------------------------
def write_csv(path: Path, columns: list[str], rows: list[list]) -> Path:
    """Write a small CSV with a header row and the given rows."""
    pd.DataFrame(rows, columns=columns).to_csv(path, index=False)
    return path


def make_api_file(directory: Path, year: int, cls: str, n_rows: int = 3,
                  features: tuple[str, ...] = ("f_a", "f_b", "f_c")) -> Path:
    """Write a synthetic sampled_<year>_<cls>_api.csv with apkname + features."""
    columns = ["apkname", *features]
    rows = [[f"com.app{year}{cls}{i}_hash"] + [i * 10 + j for j in range(len(features))]
            for i in range(n_rows)]
    return write_csv(directory / f"sampled_{year}_{cls}_api.csv", columns, rows)


# ---------------------------------------------------------------------------
# parse_file_name
# ---------------------------------------------------------------------------
def test_parse_file_name_malware():
    assert parse_file_name("sampled_2017_malware_api.csv") == (2017, 1)


def test_parse_file_name_benign():
    assert parse_file_name("sampled_2014_benign_api.csv") == (2014, 0)


def test_parse_file_name_full_path_and_path_object(tmp_path):
    full = tmp_path / "sub" / "sampled_2017_malware_api.csv"
    assert parse_file_name(full) == (2017, 1)          # Path object
    assert parse_file_name(str(full)) == (2017, 1)     # full path as str
    assert parse_file_name(Path("sampled_2014_benign_api.csv")) == (2014, 0)


def test_parse_file_name_returns_ints():
    year, label = parse_file_name("sampled_2020_benign_api.csv")
    assert isinstance(year, int) and isinstance(label, int)


@pytest.mark.parametrize("bad_name", [
    "sampled_2017_unknown_api.csv",
    "2017_malware.csv",
    "sampled_17_malware_api.csv",
    "sampled_2017_malware_api.txt",
    "sampled_2017_Malware_api.csv",
])
def test_parse_file_name_rejects_invalid(bad_name):
    with pytest.raises(ValueError):
        parse_file_name(bad_name)


# ---------------------------------------------------------------------------
# drop_first_column
# ---------------------------------------------------------------------------
def test_drop_first_column_by_position():
    df = pd.DataFrame({"apkname": ["a", "b", "c"], "x": [1, 2, 3],
                       "y": [4, 5, 6], "z": [7, 8, 9]})
    out = drop_first_column(df)
    assert list(out.columns) == ["x", "y", "z"]
    assert len(out) == 3
    pd.testing.assert_frame_equal(out, df[["x", "y", "z"]])


def test_drop_first_column_is_positional_not_by_name():
    # First column is not called apkname: it must still be the one dropped.
    df = pd.DataFrame({"id": ["a", "b"], "apkname": [1, 2], "y": [3, 4]})
    out = drop_first_column(df)
    assert list(out.columns) == ["apkname", "y"]


def test_drop_first_column_keeps_row_order():
    df = pd.DataFrame({"apkname": list("dcba"), "x": [40, 30, 20, 10]},
                      index=[3, 2, 1, 0])
    out = drop_first_column(df)
    assert list(out["x"]) == [40, 30, 20, 10]
    assert list(out.index) == [3, 2, 1, 0]


def test_drop_first_column_returns_copy():
    df = pd.DataFrame({"apkname": ["a"], "x": [1]})
    out = drop_first_column(df)
    out.loc[:, "x"] = 99
    assert df.loc[0, "x"] == 1


def test_drop_first_column_one_column_raises():
    with pytest.raises(ValueError):
        drop_first_column(pd.DataFrame({"apkname": ["a", "b"]}))


# ---------------------------------------------------------------------------
# load_file
# ---------------------------------------------------------------------------
def test_load_file_shape_and_columns(tmp_path):
    path = make_api_file(tmp_path, 2017, "malware", n_rows=4)
    k = 4  # apkname + 3 features
    df = load_file(path)
    assert df.shape == (4, (k - 1) + 3)
    assert "apkname" not in df.columns
    for col in META:
        assert col in df.columns
    assert get_feature_columns(df) == ["f_a", "f_b", "f_c"]


def test_load_file_header_not_data_and_values_unchanged(tmp_path):
    path = write_csv(tmp_path / "sampled_2015_benign_api.csv",
                     ["apkname", "f_a", "f_b"],
                     [["app1", 0, 7], ["app2", 3, 0], ["app3", 12, 5]])
    df = load_file(path)
    assert len(df) == 3  # header row is not read as data
    assert list(df["f_a"]) == [0, 3, 12]
    assert list(df["f_b"]) == [7, 0, 5]


def test_load_file_metadata_from_file_name(tmp_path):
    mal = load_file(make_api_file(tmp_path, 2017, "malware"))
    ben = load_file(make_api_file(tmp_path, 2014, "benign"))
    assert set(mal["label"]) == {1} and set(mal["year"]) == {2017}
    assert set(ben["label"]) == {0} and set(ben["year"]) == {2014}
    assert set(mal["source_file"]) == {"sampled_2017_malware_api.csv"}
    assert mal["label"].dtype == np.int8


def test_load_file_feature_dtypes_int32(tmp_path):
    df = load_file(make_api_file(tmp_path, 2016, "benign"))
    for col in get_feature_columns(df):
        assert df[col].dtype == np.int32, f"{col} is {df[col].dtype}"
        assert df[col].dtype not in (np.int64, np.float64)


def test_load_file_first_column_not_apkname_raises(tmp_path):
    path = write_csv(tmp_path / "sampled_2017_malware_api.csv",
                     ["package", "f_a", "f_b"], [["app1", 1, 2]])
    with pytest.raises(ValueError):
        load_file(path)


def test_load_file_invalid_name_raises(tmp_path):
    path = write_csv(tmp_path / "sampled_2017_other_api.csv",
                     ["apkname", "f_a"], [["app1", 1]])
    with pytest.raises(ValueError):
        load_file(path)


@pytest.mark.parametrize("clash", ["year", "label", "source_file"])
def test_load_file_existing_metadata_column_raises(tmp_path, clash):
    path = write_csv(tmp_path / "sampled_2017_malware_api.csv",
                     ["apkname", "f_a", clash], [["app1", 1, 2]])
    with pytest.raises(ValueError):
        load_file(path)


# ---------------------------------------------------------------------------
# check_columns_identical
# ---------------------------------------------------------------------------
def test_check_columns_identical_passes_for_same_columns(tmp_path):
    a = load_file(make_api_file(tmp_path, 2017, "benign"))
    b = load_file(make_api_file(tmp_path, 2017, "malware"))
    check_columns_identical({"sampled_2017_benign_api.csv": a,
                             "sampled_2017_malware_api.csv": b})


def test_check_columns_identical_different_name_same_year_raises(tmp_path):
    a = load_file(make_api_file(tmp_path, 2017, "benign", features=("f_a", "f_b", "f_c")))
    b = load_file(make_api_file(tmp_path, 2017, "malware", features=("f_a", "f_b", "f_X")))
    with pytest.raises(ValueError):
        check_columns_identical({"sampled_2017_benign_api.csv": a,
                                 "sampled_2017_malware_api.csv": b})


def test_check_columns_identical_different_order_same_year_raises(tmp_path):
    a = load_file(make_api_file(tmp_path, 2017, "benign", features=("f_a", "f_b", "f_c")))
    b = load_file(make_api_file(tmp_path, 2017, "malware", features=("f_b", "f_a", "f_c")))
    with pytest.raises(ValueError):
        check_columns_identical({"sampled_2017_benign_api.csv": a,
                                 "sampled_2017_malware_api.csv": b})


def test_check_columns_identical_checks_every_file_not_only_pairs(tmp_path):
    # Third file differs; the check must reach it.
    frames = {}
    for year, cls, feats in [(2014, "benign", ("f_a", "f_b")),
                             (2014, "malware", ("f_a", "f_b")),
                             (2015, "benign", ("f_a", "f_c"))]:
        p = make_api_file(tmp_path, year, cls, features=feats)
        frames[p.name] = load_file(p)
    with pytest.raises(ValueError):
        check_columns_identical(frames)


# ---------------------------------------------------------------------------
# list_data_files
# ---------------------------------------------------------------------------
def test_list_data_files_ignores_non_csv(tmp_path):
    make_api_file(tmp_path, 2015, "malware")
    make_api_file(tmp_path, 2014, "benign")
    (tmp_path / "notes.txt").write_text("not data")
    (tmp_path / "sampled_2016_benign_api.txt").write_text("not csv")
    files = list_data_files(tmp_path)
    assert [f.name for f in files] == ["sampled_2014_benign_api.csv",
                                       "sampled_2015_malware_api.csv"]


def test_list_data_files_missing_folder_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        list_data_files(tmp_path / "does_not_exist")


def test_list_data_files_empty_folder_raises(tmp_path):
    empty = tmp_path / "empty"
    empty.mkdir()
    (empty / "readme.txt").write_text("no csv here")
    with pytest.raises(FileNotFoundError):
        list_data_files(empty)


# ---------------------------------------------------------------------------
# load_dataset / summarize_dataset on synthetic data
# ---------------------------------------------------------------------------
def test_load_dataset_synthetic_combines_all_files(tmp_path):
    for year in (2014, 2015):
        for cls in ("benign", "malware"):
            make_api_file(tmp_path, year, cls, n_rows=2)
    df = load_dataset(tmp_path)
    assert len(df) == 8
    assert "apkname" not in df.columns
    assert list(df.index) == list(range(8))  # ignore_index
    assert set(df["label"]) == {0, 1}
    assert set(df["year"]) == {2014, 2015}
    # Rows keep file order (files sorted by name).
    assert list(df["source_file"]) == (
        ["sampled_2014_benign_api.csv"] * 2 + ["sampled_2014_malware_api.csv"] * 2
        + ["sampled_2015_benign_api.csv"] * 2 + ["sampled_2015_malware_api.csv"] * 2)


def test_load_dataset_synthetic_mismatched_columns_raises(tmp_path):
    make_api_file(tmp_path, 2014, "benign", features=("f_a", "f_b"))
    make_api_file(tmp_path, 2014, "malware", features=("f_b", "f_a"))
    with pytest.raises(ValueError):
        load_dataset(tmp_path)


def test_summarize_dataset_synthetic(tmp_path):
    make_api_file(tmp_path, 2014, "benign", n_rows=3)
    make_api_file(tmp_path, 2014, "malware", n_rows=3)
    make_api_file(tmp_path, 2015, "benign", n_rows=2)
    make_api_file(tmp_path, 2015, "malware", n_rows=2)
    summary = summarize_dataset(load_dataset(tmp_path))
    for col in ("year", "n_files", "n_rows", "n_benign", "n_malware", "n_features"):
        assert col in summary.columns
    s = summary.set_index("year")
    assert list(s.index) == [2014, 2015]
    assert s.loc[2014, "n_rows"] == 6 and s.loc[2015, "n_rows"] == 4
    assert s.loc[2014, "n_benign"] == 3 and s.loc[2014, "n_malware"] == 3
    assert (s["n_files"] == 2).all()
    assert (s["n_features"] == 3).all()


# ---------------------------------------------------------------------------
# config
# ---------------------------------------------------------------------------
def test_config_random_state():
    assert config.RANDOM_STATE == 42


def test_config_data_dir_from_project_root():
    assert config.PROJECT_ROOT == PROJECT_ROOT
    assert config.DATA_DIR == config.PROJECT_ROOT / "input_data"
    assert config.RESULTS_DIR == config.PROJECT_ROOT / "results"


def test_config_constants_match_agents_md():
    assert config.LABEL_MAP == {"benign": 0, "malware": 1}
    assert config.N_FEATURES == EXPECTED_N_FEATURES
    assert dict(config.EXPECTED_ROWS_PER_FILE) == EXPECTED_ROWS_PER_FILE
    assert tuple(config.ALL_YEARS) == tuple(range(2014, 2022))
    assert config.FEATURE_DTYPE == np.int32


# ---------------------------------------------------------------------------
# Real data (required; skipped only if input_data/ is missing)
# ---------------------------------------------------------------------------
requires_real_data = pytest.mark.skipif(
    not REAL_DATA_DIR.is_dir(),
    reason="input_data/ is missing: unzip input_data.zip into the project root",
)


@pytest.fixture(scope="module")
def real_df() -> pd.DataFrame:
    """Load the full real dataset once for this module (about 20 s)."""
    if not REAL_DATA_DIR.is_dir():
        pytest.skip("input_data/ is missing")
    return load_dataset(REAL_DATA_DIR)


@requires_real_data
def test_real_sixteen_files_two_per_year():
    files = list_data_files(REAL_DATA_DIR)
    assert len(files) == 16
    parsed = [parse_file_name(f) for f in files]
    for year in range(2014, 2022):
        assert sorted(lbl for y, lbl in parsed if y == year) == [0, 1]


@requires_real_data
def test_real_raw_files_have_1849_columns_first_is_apkname():
    for f in list_data_files(REAL_DATA_DIR):
        header = pd.read_csv(f, nrows=0)
        assert header.shape[1] == EXPECTED_COLUMNS_IN_FILE, f.name
        assert header.columns[0] == "apkname", f.name


@requires_real_data
def test_real_total_rows(real_df):
    assert len(real_df) == EXPECTED_TOTAL_ROWS


@requires_real_data
def test_real_rows_per_file(real_df):
    counts = real_df.groupby("source_file").size()
    assert len(counts) == 16
    for name, n in counts.items():
        year, _ = parse_file_name(name)
        assert n == EXPECTED_ROWS_PER_FILE[year], f"{name}: {n}"


@requires_real_data
def test_real_feature_columns_after_drop(real_df):
    features = get_feature_columns(real_df)
    assert len(features) == EXPECTED_N_FEATURES
    assert "apkname" not in real_df.columns
    assert real_df.shape[1] == EXPECTED_N_FEATURES + 3
    for col in META:
        assert col not in features


@requires_real_data
def test_real_balanced_classes_per_year(real_df):
    counts = real_df.groupby(["year", "label"]).size().unstack()
    for year, expected in EXPECTED_ROWS_PER_FILE.items():
        assert counts.loc[year, 0] == expected, year
        assert counts.loc[year, 1] == expected, year


@requires_real_data
def test_real_labels_and_years(real_df):
    assert set(real_df["label"].unique()) == {0, 1}
    assert sorted(real_df["year"].unique()) == list(range(2014, 2022))


@requires_real_data
def test_real_columns_identical_across_files(real_df):
    # The headers of all 16 raw files are identical (names and order).
    headers = {f.name: list(pd.read_csv(f, nrows=0).columns)
               for f in list_data_files(REAL_DATA_DIR)}
    first = next(iter(headers.values()))
    for name, cols in headers.items():
        assert cols == first, name
    # And the code's own check passes on header-only frames.
    frames = {name: pd.DataFrame(columns=cols[1:]) for name, cols in headers.items()}
    check_columns_identical(frames)
    # Combined frame has no missing values (mismatched columns would add NaN).
    assert not real_df[get_feature_columns(real_df)].isna().any().any()


@requires_real_data
def test_real_feature_dtypes_int32(real_df):
    dtypes = real_df[get_feature_columns(real_df)].dtypes
    bad = dtypes[dtypes != np.int32]
    assert bad.empty, f"non-int32 feature columns: {dict(bad.head())}"


@requires_real_data
def test_real_features_non_negative(real_df):
    values = real_df[get_feature_columns(real_df)].to_numpy()
    assert values.min() >= 0


@requires_real_data
def test_real_summary_matches_agents_md(real_df):
    s = summarize_dataset(real_df).set_index("year")
    assert list(s.index) == list(range(2014, 2022))
    for year, per_file in EXPECTED_ROWS_PER_FILE.items():
        assert s.loc[year, "n_files"] == 2
        assert s.loc[year, "n_rows"] == 2 * per_file
        assert s.loc[year, "n_benign"] == per_file
        assert s.loc[year, "n_malware"] == per_file
        assert s.loc[year, "n_features"] == EXPECTED_N_FEATURES


# ===========================================================================
# Re-test after fixes R1-R3 (2026-10-28)
# ===========================================================================
from src.data_loading import validate_dataset  # noqa: E402  (R1, added after the fix)
from src.main import main  # noqa: E402

CLASS_NAMES = {0: "benign", 1: "malware"}


def make_valid_combined_frame(feature_dtype=np.uint8) -> pd.DataFrame:
    """Build an in-memory frame shaped like the real combined dataset.

    16 files (2014-2021, one benign + one malware each), the verified row
    counts from AGENTS.md (99,000 rows) and 1,848 all-zero feature columns.
    uint8 keeps it at about 180 MB; R1 does not include a dtype check.
    """
    years, labels, sources = [], [], []
    for year in range(2014, 2022):
        for label in (0, 1):
            n = EXPECTED_ROWS_PER_FILE[year]
            years.append(np.full(n, year, dtype=np.int64))
            labels.append(np.full(n, label, dtype=np.int8))
            sources.append(np.full(n, f"sampled_{year}_{CLASS_NAMES[label]}_api.csv",
                                   dtype=object))
    n_rows = sum(len(y) for y in years)
    df = pd.DataFrame(np.zeros((n_rows, EXPECTED_N_FEATURES), dtype=feature_dtype),
                      columns=[f"api_{i}" for i in range(EXPECTED_N_FEATURES)])
    df["year"] = np.concatenate(years)
    df["label"] = np.concatenate(labels)
    df["source_file"] = np.concatenate(sources)
    return df


@pytest.fixture(scope="module")
def valid_frame() -> pd.DataFrame:
    """A valid synthetic combined frame, built once; tests must not mutate it."""
    return make_valid_combined_frame()


# ---------------------------------------------------------------------------
# R1: validate_dataset (synthetic)
# ---------------------------------------------------------------------------
def test_validate_dataset_accepts_valid_frame(valid_frame):
    assert len(valid_frame) == EXPECTED_TOTAL_ROWS
    validate_dataset(valid_frame)  # must not raise


def test_validate_dataset_does_not_modify_frame(valid_frame):
    before_shape = valid_frame.shape
    before_cols = list(valid_frame.columns)
    validate_dataset(valid_frame)
    assert valid_frame.shape == before_shape
    assert list(valid_frame.columns) == before_cols


@pytest.mark.parametrize("missing_year", [2014, 2021])
def test_validate_dataset_missing_year_raises(valid_frame, missing_year):
    df = valid_frame[valid_frame["year"] != missing_year]
    with pytest.raises(ValueError):
        validate_dataset(df)


@pytest.mark.parametrize("extra_year", [1999, 2013, 2022])
def test_validate_dataset_extra_year_raises(valid_frame, extra_year):
    # Add a complete, balanced extra year (1,500 rows per file).
    extra = valid_frame[valid_frame["year"] == 2021].copy()
    extra["year"] = extra_year
    extra["source_file"] = extra["source_file"].str.replace("2021", str(extra_year))
    df = pd.concat([valid_frame, extra], ignore_index=True)
    with pytest.raises(ValueError):
        validate_dataset(df)


def test_validate_dataset_year_missing_malware_file_raises(valid_frame):
    # 2019 keeps only its benign file (all other files are correct).
    mask = ~((valid_frame["year"] == 2019) & (valid_frame["label"] == 1))
    with pytest.raises(ValueError):
        validate_dataset(valid_frame[mask])


def test_validate_dataset_year_missing_benign_file_raises(valid_frame):
    mask = ~((valid_frame["year"] == 2016) & (valid_frame["label"] == 0))
    with pytest.raises(ValueError):
        validate_dataset(valid_frame[mask])


def test_validate_dataset_year_with_two_benign_files_raises(valid_frame):
    # 2020 has two benign files and no malware file (row counts unchanged).
    df = valid_frame.copy()
    mal_2020 = (df["year"] == 2020) & (df["label"] == 1)
    df.loc[mal_2020, "label"] = np.int8(0)
    with pytest.raises(ValueError):
        validate_dataset(df)


def test_validate_dataset_year_with_third_file_raises(valid_frame):
    # A third, correctly sized file for 2019 (a second malware file).
    extra = valid_frame[(valid_frame["year"] == 2019) & (valid_frame["label"] == 1)].copy()
    extra["source_file"] = "sampled_2019_malware_api_copy.csv"
    df = pd.concat([valid_frame, extra], ignore_index=True)
    with pytest.raises(ValueError):
        validate_dataset(df)


@pytest.mark.parametrize("year,label", [(2015, 0), (2018, 1), (2021, 0)])
def test_validate_dataset_file_one_row_short_raises(valid_frame, year, label):
    idx = valid_frame.index[(valid_frame["year"] == year)
                            & (valid_frame["label"] == label)][0]
    with pytest.raises(ValueError):
        validate_dataset(valid_frame.drop(index=idx))


def test_validate_dataset_file_one_row_extra_raises(valid_frame):
    # One duplicated row in the 2017 malware file (9,001 rows).
    row = valid_frame[(valid_frame["year"] == 2017) & (valid_frame["label"] == 1)].iloc[[0]]
    df = pd.concat([valid_frame, row], ignore_index=True)
    with pytest.raises(ValueError):
        validate_dataset(df)


def test_validate_dataset_assignment_row_counts_raise(valid_frame):
    # 1,500 rows in every file (as ASSIGNMENT.md says) must NOT pass:
    # 2014-2018 must have 9,000 rows per file (AGENTS.md).
    parts = [g.iloc[:1500] for _, g in valid_frame.groupby("source_file", sort=False)]
    df = pd.concat(parts, ignore_index=True)
    with pytest.raises(ValueError):
        validate_dataset(df)


def test_validate_dataset_one_feature_missing_raises(valid_frame):
    df = valid_frame.drop(columns=["api_0"])
    assert len(get_feature_columns(df)) == EXPECTED_N_FEATURES - 1
    with pytest.raises(ValueError):
        validate_dataset(df)


def test_validate_dataset_one_feature_extra_raises(valid_frame):
    df = valid_frame.copy()
    df["api_extra"] = np.uint8(0)
    assert len(get_feature_columns(df)) == EXPECTED_N_FEATURES + 1
    with pytest.raises(ValueError):
        validate_dataset(df)


def test_validate_dataset_small_loaded_frame_raises(tmp_path):
    # A tiny loaded dataset (2 years, 3 rows per file, 3 features) is invalid.
    for year in (2014, 2015):
        for cls in ("benign", "malware"):
            make_api_file(tmp_path, year, cls, n_rows=3)
    with pytest.raises(ValueError):
        validate_dataset(load_dataset(tmp_path))


def test_main_rejects_incomplete_dataset(tmp_path):
    # main must validate: a well-formed but incomplete dataset is rejected.
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    for year in (2014, 2015):
        for cls in ("benign", "malware"):
            make_api_file(data_dir, year, cls, n_rows=2)
    with pytest.raises(ValueError):
        main(data_dir=data_dir, results_dir=tmp_path / "results")


def test_main_calls_validate_dataset_spy(tmp_path, monkeypatch):
    # Spy on validate_dataset under whichever name main uses.
    import src.data_loading as dl
    import src.main as main_mod

    calls = []

    def spy(df):
        calls.append(df.shape)
        raise RuntimeError("validate_dataset was called")

    monkeypatch.setattr(dl, "validate_dataset", spy)
    if hasattr(main_mod, "validate_dataset"):
        monkeypatch.setattr(main_mod, "validate_dataset", spy)
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    make_api_file(data_dir, 2014, "benign", n_rows=2)
    make_api_file(data_dir, 2014, "malware", n_rows=2)
    with pytest.raises(RuntimeError, match="validate_dataset was called"):
        main(data_dir=data_dir, results_dir=tmp_path / "results")
    assert calls == [(4, 3 + 3)]  # the combined frame: 4 rows, 3 features + 3 meta


# ---------------------------------------------------------------------------
# R2: load_dataset rejects years outside 2014-2021
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("bad_year", [1999, 2013, 2022, 2030])
def test_load_dataset_rejects_year_outside_range(tmp_path, bad_year):
    make_api_file(tmp_path, 2014, "benign")
    make_api_file(tmp_path, 2014, "malware")
    make_api_file(tmp_path, bad_year, "benign")
    with pytest.raises(ValueError):
        load_dataset(tmp_path)


def test_load_dataset_rejects_only_out_of_range_file(tmp_path):
    # Only a 1999 file exists; its name is valid, so the year is the problem.
    path = make_api_file(tmp_path, 1999, "benign")
    assert parse_file_name(path) == (1999, 0)
    with pytest.raises(ValueError):
        load_dataset(tmp_path)


@pytest.mark.parametrize("year", [2014, 2021])
def test_load_dataset_accepts_boundary_years(tmp_path, year):
    make_api_file(tmp_path, year, "benign")
    make_api_file(tmp_path, year, "malware")
    df = load_dataset(tmp_path)
    assert set(df["year"]) == {year}


# ---------------------------------------------------------------------------
# R3: get_feature_columns never returns apkname
# ---------------------------------------------------------------------------
def test_get_feature_columns_excludes_apkname_first():
    df = pd.DataFrame({"apkname": ["a"], "f_a": [1], "f_b": [2],
                       "label": [0], "year": [2014], "source_file": ["x.csv"]})
    assert get_feature_columns(df) == ["f_a", "f_b"]


def test_get_feature_columns_excludes_apkname_any_position():
    df = pd.DataFrame({"f_a": [1], "apkname": ["a"], "year": [2014], "f_b": [2]})
    assert get_feature_columns(df) == ["f_a", "f_b"]


def test_get_feature_columns_raw_frame_without_metadata():
    raw = pd.DataFrame({"apkname": ["a", "b"], "f_a": [1, 2], "f_b": [3, 4]})
    assert get_feature_columns(raw) == ["f_a", "f_b"]


def test_get_feature_columns_keeps_order_of_other_columns():
    cols = ["z_api", "apkname", "a_api", "label", "m_api", "source_file"]
    df = pd.DataFrame([[1, "x", 2, 0, 3, "f.csv"]], columns=cols)
    assert get_feature_columns(df) == ["z_api", "a_api", "m_api"]


# ---------------------------------------------------------------------------
# R1 on real data
# ---------------------------------------------------------------------------
@requires_real_data
def test_real_validate_dataset_accepts_real_data(real_df):
    validate_dataset(real_df)  # must not raise
