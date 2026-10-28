"""Project-wide constants: paths, labels, years and expected data shapes.

This module holds constants only and does no work at import time.
"""

import re
from pathlib import Path

import numpy as np

# --- Paths (built from the project root, never hard-coded) -------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "input_data"
RESULTS_DIR = PROJECT_ROOT / "results"

# --- Reproducibility ---------------------------------------------------------
RANDOM_STATE = 42

# --- File names and labels ---------------------------------------------------
# Example file name: sampled_2017_malware_api.csv
FILE_NAME_PATTERN = re.compile(
    r"^sampled_(?P<year>\d{4})_(?P<label>benign|malware)_api\.csv$"
)
# benign = goodware = 0, malware = 1 (the positive class)
LABEL_MAP = {"benign": 0, "malware": 1}
POSITIVE_LABEL = 1

# --- Column names ------------------------------------------------------------
ID_COLUMN = "apkname"  # first column of every file; an identifier, dropped
LABEL_COLUMN = "label"
YEAR_COLUMN = "year"
SOURCE_FILE_COLUMN = "source_file"
# Metadata columns added during loading; they are never features.
META_COLUMNS = (LABEL_COLUMN, YEAR_COLUMN, SOURCE_FILE_COLUMN)

# --- Years and the default split by year -------------------------------------
ALL_YEARS = tuple(range(2014, 2022))
TRAIN_YEARS = (2014, 2015, 2016)
TEST_YEARS = (2017, 2018, 2019, 2020, 2021)

# --- Expected shapes (verified in AGENTS.md) ---------------------------------
N_FEATURES = 1848
EXPECTED_ROWS_PER_FILE = {
    2014: 9000,
    2015: 9000,
    2016: 9000,
    2017: 9000,
    2018: 9000,
    2019: 1500,
    2020: 1500,
    2021: 1500,
}

# --- Data types and metrics --------------------------------------------------
FEATURE_DTYPE = np.int32  # API-call counts; int32 keeps memory low
PRIMARY_METRIC = "accuracy"
