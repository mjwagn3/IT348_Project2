"""Step 1: Prepare the Data.

Loads the 16 CSV files from ``input_data/``, drops the first column
(``apkname``), takes the year and the label from each file name, checks that
every file has the same feature columns, and combines everything into one
DataFrame with one row per app.
"""

from __future__ import annotations

import logging
from collections.abc import Mapping
from pathlib import Path

import numpy as np
import pandas as pd

from src.config import (
    ALL_YEARS,
    EXPECTED_ROWS_PER_FILE,
    FEATURE_DTYPE,
    FILE_NAME_PATTERN,
    ID_COLUMN,
    LABEL_COLUMN,
    LABEL_MAP,
    META_COLUMNS,
    N_FEATURES,
    SOURCE_FILE_COLUMN,
    YEAR_COLUMN,
)

logger = logging.getLogger(__name__)


def list_data_files(data_dir: Path) -> list[Path]:
    """Return the sorted CSV files in ``data_dir``.

    Raises:
        FileNotFoundError: if the folder does not exist or has no CSV files.
    """
    data_dir = Path(data_dir)
    if not data_dir.is_dir():
        raise FileNotFoundError(f"Data folder not found: {data_dir}")
    # Only *.csv files count; anything else in the folder is ignored.
    files = sorted(p for p in data_dir.glob("*.csv") if p.is_file())
    if not files:
        raise FileNotFoundError(f"No CSV files found in {data_dir}")
    return files


def parse_file_name(path: Path | str) -> tuple[int, int]:
    """Parse ``(year, label)`` from a name like ``sampled_2017_malware_api.csv``.

    Only the base name is matched, so a full path works too. The label is
    returned already mapped to 0 (benign) or 1 (malware).

    Raises:
        ValueError: if the base name does not match ``FILE_NAME_PATTERN``.
    """
    name = Path(path).name
    match = FILE_NAME_PATTERN.match(name)
    if match is None:
        raise ValueError(
            f"File name {name!r} does not match the pattern "
            f"{FILE_NAME_PATTERN.pattern!r}"
        )
    return int(match.group("year")), LABEL_MAP[match.group("label")]


def drop_first_column(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of ``df`` without its first column (dropped by position).

    Raises:
        ValueError: if ``df`` has fewer than 2 columns.
    """
    if df.shape[1] < 2:
        raise ValueError(
            f"Cannot drop the first column of a frame with {df.shape[1]} column(s)"
        )
    return df.iloc[:, 1:].copy()


def load_file(path: Path) -> pd.DataFrame:
    """Load one CSV, drop ``apkname`` and add ``year``, ``label`` and ``source_file``.

    The features are read as ``int32`` instead of the default ``int64``.

    Raises:
        ValueError: if the file name is invalid, if the first column is not
            ``apkname``, or if the file already has a metadata column.
    """
    path = Path(path)
    # 1. The year and the label come only from the file name.
    year, label = parse_file_name(path)

    # 2. Read the header first, so every column can get an explicit dtype,
    #    and check that the column we are about to drop really is apkname.
    header = pd.read_csv(path, nrows=0).columns.tolist()
    if not header or header[0] != ID_COLUMN:
        first = header[0] if header else None
        raise ValueError(
            f"{path.name}: first column is {first!r}, expected {ID_COLUMN!r}"
        )
    clashes = [c for c in header if c in META_COLUMNS]
    if clashes:
        raise ValueError(f"{path.name}: already has metadata column(s) {clashes}")

    # 3. Read the data: apkname as text, every feature column as int32.
    dtypes = {col: FEATURE_DTYPE for col in header[1:]}
    dtypes[ID_COLUMN] = str
    raw = pd.read_csv(path, dtype=dtypes)

    # 4. Discard the first column (apkname), by position.
    df = drop_first_column(raw)
    del raw

    # 5. Add the metadata columns (never used as features).
    df[YEAR_COLUMN] = np.full(len(df), year, dtype=np.int16)
    df[LABEL_COLUMN] = np.full(len(df), label, dtype=np.int8)
    df[SOURCE_FILE_COLUMN] = path.name

    logger.info(
        "Loaded %s: year=%d label=%d shape=%s (%d features)",
        path.name, year, label, df.shape, df.shape[1] - len(META_COLUMNS),
    )
    return df


def check_columns_identical(frames: Mapping[str, pd.DataFrame]) -> None:
    """Check that every frame has the same feature columns, in the same order.

    The first frame is the reference. Each file holds one class, so a column
    that differs between files could leak the label.

    Raises:
        ValueError: naming the first file whose feature columns differ.
    """
    if not frames:
        return
    names = list(frames)
    reference = get_feature_columns(frames[names[0]])
    for name in names[1:]:
        if get_feature_columns(frames[name]) != reference:
            raise ValueError(
                f"Feature columns of {name!r} differ from those of "
                f"{names[0]!r} (names or order)"
            )


def get_feature_columns(df: pd.DataFrame) -> list[str]:
    """Return every column except the metadata and ID columns, in order.

    ``apkname`` (``ID_COLUMN``) is excluded too, so it can never be returned
    as a feature even if a raw frame that still has it is passed in.
    """
    excluded = {*META_COLUMNS, ID_COLUMN}
    return [c for c in df.columns if c not in excluded]


def load_dataset(data_dir: Path) -> pd.DataFrame:
    """Load every CSV file in ``data_dir`` and combine them into one DataFrame.

    Files are processed in sorted name order, and rows keep that order.
    The ``source_file`` column is returned as a ``category`` dtype.

    Raises:
        ValueError: if a file's year (from its name) is not in ``ALL_YEARS``,
            or for any error raised by ``load_file`` / ``check_columns_identical``.
    """
    # 1. Find the CSV files.
    files = list_data_files(data_dir)
    logger.info("Found %d CSV files in %s", len(files), data_dir)

    # 1b. Reject files for years outside the study period before reading them,
    #     so a stray but well-formed file cannot be loaded silently.
    for path in files:
        year, _ = parse_file_name(path)
        if year not in ALL_YEARS:
            raise ValueError(
                f"{path.name}: year {year} is not in ALL_YEARS "
                f"({ALL_YEARS[0]}-{ALL_YEARS[-1]})"
            )

    # 2. Load each file (drop apkname, add year / label / source_file).
    frames = {path.name: load_file(path) for path in files}

    # 3. Check that all files have identical feature columns before combining.
    check_columns_identical(frames)

    # 4. Combine all files into one dataset, one row per app.
    combined = pd.concat(list(frames.values()), ignore_index=True)

    # 5. Store source_file as a category (review R4): 16 distinct names for
    #    ~99k rows. Done after concat, because concatenating categoricals with
    #    different categories would fall back to a plain string column.
    combined[SOURCE_FILE_COLUMN] = combined[SOURCE_FILE_COLUMN].astype("category")
    logger.info("Combined dataset shape: %s", combined.shape)
    return combined


def validate_dataset(df: pd.DataFrame) -> None:
    """Check the combined dataset against the verified facts in ``config``.

    Checks that the years are exactly ``ALL_YEARS``, that every year has
    exactly one benign and one malware file, that every file has
    ``EXPECTED_ROWS_PER_FILE[year]`` rows, and that there are ``N_FEATURES``
    feature columns.

    Raises:
        ValueError: describing every mismatch found.
    """
    errors: list[str] = []

    # 1. The years must be exactly the study period.
    years = sorted(int(y) for y in df[YEAR_COLUMN].unique())
    if years != sorted(ALL_YEARS):
        missing = sorted(set(ALL_YEARS) - set(years))
        extra = sorted(set(years) - set(ALL_YEARS))
        errors.append(f"years {years} differ from ALL_YEARS (missing {missing}, extra {extra})")

    # 2. Each year needs exactly one benign and one malware file, and each
    #    file needs the expected number of rows.
    per_file = df.groupby(
        [YEAR_COLUMN, LABEL_COLUMN, SOURCE_FILE_COLUMN], sort=True, observed=True
    ).size()
    for year in ALL_YEARS:
        if year not in years:
            continue
        expected_rows = EXPECTED_ROWS_PER_FILE[year]
        for name, label in LABEL_MAP.items():
            try:
                files = per_file.loc[(year, label)]
            except KeyError:
                files = pd.Series(dtype=int)
            if len(files) != 1:
                errors.append(
                    f"year {year}: expected 1 {name} file, found {len(files)} "
                    f"({list(files.index)})"
                )
                continue
            file_name, n_rows = files.index[0], int(files.iloc[0])
            if n_rows != expected_rows:
                errors.append(
                    f"{file_name}: {n_rows} rows, expected {expected_rows}"
                )

    # 3. The number of feature columns must match.
    n_features = len(get_feature_columns(df))
    if n_features != N_FEATURES:
        errors.append(f"{n_features} feature columns, expected {N_FEATURES}")

    if errors:
        raise ValueError("Dataset validation failed:\n- " + "\n- ".join(errors))
    logger.info(
        "Dataset validated: years %d-%d, 2 files per year, expected row counts, "
        "%d features",
        ALL_YEARS[0], ALL_YEARS[-1], N_FEATURES,
    )


def summarize_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize the combined dataset with one row per year.

    Columns: ``year``, ``n_files``, ``n_rows``, ``n_benign``, ``n_malware``,
    ``n_features``.
    """
    n_features = len(get_feature_columns(df))
    rows = []
    # One summary row per year, in ascending year order.
    for year, group in df.groupby(YEAR_COLUMN, sort=True):
        labels = group[LABEL_COLUMN]
        rows.append(
            {
                "year": int(year),
                "n_files": int(group[SOURCE_FILE_COLUMN].nunique()),
                "n_rows": int(len(group)),
                "n_benign": int((labels == LABEL_MAP["benign"]).sum()),
                "n_malware": int((labels == LABEL_MAP["malware"]).sum()),
                "n_features": n_features,
            }
        )
    return pd.DataFrame(
        rows,
        columns=["year", "n_files", "n_rows", "n_benign", "n_malware", "n_features"],
    )
