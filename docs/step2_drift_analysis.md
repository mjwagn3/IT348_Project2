# Step 2: Drift Analysis (Handle Data Drift)

All numbers below come from a real run of `python -m src.main` on the 16 CSV files in `input_data/` (2026-10-28, Python 3.12.10, scipy 1.18.1, matplotlib 3.11.1), **after the Step 2 review fixes** (see "Fixes after review" at the end). The run writes every table below to `results/`. Step 2 took **90.6 s** of the run (the whole command took 114 s, including the ~21 s Step 1 load). Before the fixes Step 2 took 205 s.

## How drift was measured

**Test.** For every feature, the two-sample **Kolmogorov–Smirnov (KS) test** (`scipy.stats.ks_2samp`, two-sided, `method="asymp"`) compares the distribution of that API-call count in one sample of apps with its distribution in another. The KS statistic is the largest gap between the two empirical CDFs. It runs from 0 (same distribution) to 1 (no overlap at all).

**Main measure: the KS statistic.** The KS statistic is an effect size, so it is the main drift measure in this report. The **share of features with p < 0.05** is only secondary, and it is **uncorrected**: each pair runs about 1,000 tests (one per tested feature) with no multiple-testing correction, so about 5% of the tested features would be "significant" with no drift at all. It also grows with the sample size, and KS p-values are only approximate (conservative) for these heavily tied, mostly-zero counts.

**Features tested.** All 1,848 API-call columns from `get_feature_columns`. `label`, `year`, `source_file` and `apkname` are never tested; `src/drift.py` checks this explicitly and raises `ValueError` otherwise. Malware and goodware rows are pooled within each year.

**Constant features.** A feature that is constant **and equal** in both samples (almost always an API call that is never used, i.e. all zero) cannot drift, so it gets statistic 0 and p-value 1 without calling scipy. 652 of the 1,848 features are zero in all 99,000 apps. So two means are reported:
- **mean KS over all 1,848 features** (constant-and-equal features count as 0, which pulls the mean down by roughly half), and
- **mean KS over the tested features** only, together with the **number of features tested** for that pair.

**Samples compared and their sizes** (code in `src/drift.py`, called from `run_drift_analysis` in `src/main.py`):

1. **Year × year** (`drift_pairs` / `drift_matrix`): every pair of years 2014–2021 (28 pairs). Every year is **subsampled to 3,000 rows** (`max_rows_per_year=3000`): 1,500 benign + 1,500 malware, drawn without replacement with `RANDOM_STATE = 42`. 3,000 is the size of the smallest years (2019–2021, which keep all their rows), so **every pair is 3,000 vs. 3,000** and the cells are comparable.
2. **Training years vs. each test year** (`top_drifting_features`): **all rows**, i.e. the pooled training years 2014–2016 (54,000 rows) against each test year on its own (18,000 rows for 2017–2018, 3,000 rows for 2019–2021). This comparison is not subsampled, so its sizes differ between test years: use the KS statistics here, not the share of p < 0.05, to compare years.

**Leakage guard 7.** This analysis reads every year, including the test years, so it is **for reporting only**. No drift result is used to select, drop or weight features or to choose models. Steps 3–7 use all 1,848 features. `drift.py` is imported only by `main.py`.

## Which years differ the most (year × year, 3,000 rows per year)

Mean KS statistic over **all 1,848 features** (`results/step2_drift_mean_ks.csv`, heatmap in `results/step2_drift_mean_ks.png`):

| year | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 |
|------|------|------|------|------|------|------|------|------|
| **2014** | 0 | 0.0140 | 0.0226 | 0.0262 | 0.0261 | 0.0313 | 0.0372 | **0.0523** |
| **2015** | 0.0140 | 0 | 0.0147 | 0.0197 | 0.0192 | 0.0255 | 0.0324 | 0.0504 |
| **2016** | 0.0226 | 0.0147 | 0 | 0.0162 | 0.0169 | 0.0257 | 0.0313 | 0.0442 |
| **2017** | 0.0262 | 0.0197 | 0.0162 | 0 | 0.0145 | 0.0278 | 0.0325 | 0.0479 |
| **2018** | 0.0261 | 0.0192 | 0.0169 | 0.0145 | 0 | 0.0171 | 0.0242 | 0.0444 |
| **2019** | 0.0313 | 0.0255 | 0.0257 | 0.0278 | 0.0171 | 0 | 0.0142 | 0.0394 |
| **2020** | 0.0372 | 0.0324 | 0.0313 | 0.0325 | 0.0242 | 0.0142 | 0 | 0.0300 |
| **2021** | **0.0523** | 0.0504 | 0.0442 | 0.0479 | 0.0444 | 0.0394 | 0.0300 | 0 |

Mean KS statistic over the **tested features only** (`results/step2_drift_mean_ks_tested.csv`). The number of features tested per pair is between **937** (2017 vs. 2018) and **1,074** (2015 vs. 2021), mean 1,003; it is listed per pair in `results/step2_drift_pairs.csv`.

| year | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 |
|------|------|------|------|------|------|------|------|------|
| **2014** | 0 | 0.0274 | 0.0437 | 0.0516 | 0.0502 | 0.0559 | 0.0694 | **0.0923** |
| **2015** | 0.0274 | 0 | 0.0279 | 0.0381 | 0.0364 | 0.0448 | 0.0590 | 0.0867 |
| **2016** | 0.0437 | 0.0279 | 0 | 0.0315 | 0.0319 | 0.0456 | 0.0575 | 0.0775 |
| **2017** | 0.0516 | 0.0381 | 0.0315 | 0 | 0.0286 | 0.0504 | 0.0611 | 0.0857 |
| **2018** | 0.0502 | 0.0364 | 0.0319 | 0.0286 | 0 | 0.0308 | 0.0456 | 0.0795 |
| **2019** | 0.0559 | 0.0448 | 0.0456 | 0.0504 | 0.0308 | 0 | 0.0253 | 0.0688 |
| **2020** | 0.0694 | 0.0590 | 0.0575 | 0.0611 | 0.0456 | 0.0253 | 0 | 0.0535 |
| **2021** | **0.0923** | 0.0867 | 0.0775 | 0.0857 | 0.0795 | 0.0688 | 0.0535 | 0 |

Secondary: **uncorrected** share of the 1,848 features with KS p < 0.05 (`results/step2_drift_share_significant.csv`), also at 3,000 vs. 3,000 rows:

| year | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 |
|------|------|------|------|------|------|------|------|------|
| **2014** | 0 | 0.124 | 0.175 | 0.179 | 0.186 | 0.205 | 0.228 | 0.246 |
| **2015** | 0.124 | 0 | 0.142 | 0.174 | 0.161 | 0.187 | 0.218 | 0.236 |
| **2016** | 0.175 | 0.142 | 0 | 0.180 | 0.160 | 0.183 | 0.222 | 0.238 |
| **2017** | 0.179 | 0.174 | 0.180 | 0 | 0.119 | 0.189 | 0.215 | 0.243 |
| **2018** | 0.186 | 0.161 | 0.160 | 0.119 | 0 | 0.146 | 0.204 | 0.230 |
| **2019** | 0.205 | 0.187 | 0.183 | 0.189 | 0.146 | 0 | 0.175 | 0.214 |
| **2020** | 0.228 | 0.218 | 0.222 | 0.215 | 0.204 | 0.175 | 0 | 0.161 |
| **2021** | 0.246 | 0.236 | 0.238 | 0.243 | 0.230 | 0.214 | 0.161 | 0 |

What the matrices show:

- **Drift grows with the time gap.** Both KS means are lowest for neighbouring years (over all features 0.014–0.015 for 2014/15, 2015/16, 2017/18 and 2019/20; over tested features 0.025–0.029) and rise steadily as the gap grows. Along the 2014 row the mean over tested features goes 0.027 → 0.044 → 0.052 → 0.050 → 0.056 → 0.069 → 0.092.
- **The most different pair is 2014 vs. 2021** (mean KS 0.0523 over all features, 0.0923 over its 1,048 tested features), followed by 2015 vs. 2021 (0.0504 / 0.0867).
- **2021 is the most different year overall.** Its mean KS to every year from 2014 to 2019 (0.039–0.052 over all features, 0.069–0.092 over tested ones) is higher than that of any pair without 2021 (the largest of those is 2014 vs. 2020: 0.037 / 0.069). Even its nearest year, 2020, is 0.030 (0.053) away, about twice the usual neighbour gap.
- **Neighbour gaps are close to the noise level.** With 3,000 rows per side, two samples from the same distribution already give KS statistics of up to roughly 0.02 per tested feature, so the neighbour values (0.025–0.029 over tested features) are only a little above sampling noise. Gaps of several years are clearly above it.
- **With equal sizes, the uncorrected share now agrees with the KS statistic**: it is lowest for neighbours (0.119–0.175) and highest for pairs with 2021 (up to 0.246). Before the fix (full rows, 18,000 vs. 3,000), it was 0.16–0.26 everywhere and looked lower for the small 2019–2021 years only because of their lower statistical power. The mean KS statistic barely changed with the subsample (e.g. 2014 vs. 2021: 0.0523 both times), as expected for an effect size.

## Training years (2014–2016) vs. each test year (all rows)

Summary per test year (`results/step2_train_vs_test_summary.csv`). The reference is always the 54,000 training rows; the test year uses all its rows. "Features with KS > 0.1" uses the named constant `LARGE_KS_THRESHOLD = 0.1` in `src/drift.py`: a gap of more than 10 percentage points between the two CDFs, far above the noise floor at these sizes.

| Test year | Rows (train / test) | Features tested | Mean KS (all 1,848) | Mean KS (tested) | Max KS | Uncorrected share p < 0.05 | Features with KS > 0.1 |
|-----------|---------------------|-----------------|---------------------|------------------|--------|----------------------------|------------------------|
| 2017 | 54,000 / 18,000 | 1,105 | 0.0184 | 0.0308 | 0.3056 | 0.244 | 103 |
| 2018 | 54,000 / 18,000 | 1,145 | 0.0187 | 0.0302 | 0.3149 | 0.244 | 115 |
| 2019 | 54,000 / 3,000 | 1,140 | 0.0256 | 0.0415 | 0.3828 | 0.208 | 153 |
| 2020 | 54,000 / 3,000 | 1,129 | 0.0322 | 0.0528 | 0.4421 | 0.235 | 220 |
| 2021 | 54,000 / 3,000 | 1,164 | 0.0480 | 0.0761 | 0.6698 | 0.250 | 314 |

The drift from the training data rises every year: the mean KS statistic over tested features goes from 0.031 (2017) to 0.076 (2021), the strongest single feature goes from 0.31 to 0.67, and the number of features with a KS statistic above 0.1 triples (103 → 314). Because the test-year sizes differ (18,000 vs. 3,000), the uncorrected share is not comparable across these rows; 2019–2021 have less statistical power and still reach similar shares.

## The features that drift most

Top 5 features per test year, from `results/step2_top_drifting_features.csv` (which holds the top 20 per year). "Mean" is the average call count per app in the 2014–2016 training data and in the test year. These come from the full-row comparison, so the review fixes did not change them. Every p-value in the top-20 lists is below 1e-212 (69 of the 100 rows underflow to 0.0).

**2017**

| Feature (API call) | KS | Mean 2014–16 | Mean 2017 |
|--------------------|----|--------------|-----------|
| `Landroid/os/Process;.myPid:()I` | 0.3056 | 3.14 | 6.74 |
| `Landroid/webkit/WebView;.getTitle:()Ljava/lang/String;` | 0.2961 | 0.62 | 1.22 |
| `Landroid/webkit/WebView;.evaluateJavascript:(Ljava/lang/String;Landroid/webkit/ValueCallback;)V` | 0.2874 | 0.58 | 1.19 |
| `Landroid/os/Handler;.obtainMessage:(IIILjava/lang/Object;)Landroid/os/Message;` | 0.2856 | 0.74 | 1.70 |
| `Ljava/lang/StringBuffer;.append:(Ljava/lang/StringBuffer;)Ljava/lang/StringBuffer;` | 0.2741 | 1.49 | 2.24 |

**2018**

| Feature (API call) | KS | Mean 2014–16 | Mean 2018 |
|--------------------|----|--------------|-----------|
| `Landroid/os/Process;.myPid:()I` | 0.3149 | 3.14 | 11.37 |
| `Landroid/os/Handler;.obtainMessage:(IIILjava/lang/Object;)Landroid/os/Message;` | 0.2764 | 0.74 | 1.98 |
| `Landroid/app/Activity;.startActivityForResult:(Landroid/content/Intent;I)V` | 0.2632 | 4.77 | 3.46 |
| `Landroid/os/Handler;.obtainMessage:(III)Landroid/os/Message;` | 0.2561 | 1.11 | 2.02 |
| `Ljava/lang/String;.valueOf:(Ljava/lang/Object;)Ljava/lang/String;` | 0.2553 | 76.78 | 225.24 |

**2019**

| Feature (API call) | KS | Mean 2014–16 | Mean 2019 |
|--------------------|----|--------------|-----------|
| `Ljava/lang/System;.loadLibrary:(Ljava/lang/String;)V` | 0.3828 | 1.66 | 4.79 |
| `Landroid/content/ContentResolver;.query:(Landroid/net/Uri;[Ljava/lang/String;Ljava/lang/String;[Ljava/lang/String;Ljava/lang/String;Landroid/os/CancellationSignal;)Landroid/database/Cursor;` | 0.3573 | 0.03 | 0.67 |
| `Ldalvik/system/DexClassLoader;.loadClass:(Ljava/lang/String;)Ljava/lang/Class;` | 0.3395 | 3.85 | 1.49 |
| `Landroid/app/Activity;.startActivityForResult:(Landroid/content/Intent;I)V` | 0.3370 | 4.77 | 3.63 |
| `Landroid/content/Intent;.addFlags:(I)Landroid/content/Intent;` | 0.3199 | 18.14 | 15.55 |

**2020**

| Feature (API call) | KS | Mean 2014–16 | Mean 2020 |
|--------------------|----|--------------|-----------|
| `Landroid/content/ContentResolver;.openFileDescriptor:(Landroid/net/Uri;Ljava/lang/String;Landroid/os/CancellationSignal;)Landroid/os/ParcelFileDescriptor;` | 0.4421 | 0.0006 | 1.44 |
| `Landroid/content/ContentResolver;.query:(...;Landroid/os/CancellationSignal;)Landroid/database/Cursor;` (same signature as in 2019) | 0.4406 | 0.03 | 0.85 |
| `Ljava/lang/System;.loadLibrary:(Ljava/lang/String;)V` | 0.3933 | 1.66 | 2.92 |
| `Landroid/os/PowerManager$WakeLock;.acquire:(J)V` | 0.3826 | 0.74 | 2.05 |
| `Ldalvik/system/DexClassLoader;.loadClass:(Ljava/lang/String;)Ljava/lang/Class;` | 0.3667 | 3.85 | 1.12 |

**2021**

| Feature (API call) | KS | Mean 2014–16 | Mean 2021 |
|--------------------|----|--------------|-----------|
| `Landroid/content/ContentResolver;.openFileDescriptor:(Landroid/net/Uri;Ljava/lang/String;Landroid/os/CancellationSignal;)Landroid/os/ParcelFileDescriptor;` | 0.6698 | 0.0006 | 2.51 |
| `Landroid/content/ContentResolver;.query:(...;Landroid/os/CancellationSignal;)Landroid/database/Cursor;` (same signature as in 2019) | 0.6653 | 0.03 | 1.13 |
| `Ljava/lang/String;.getBytes:(Ljava/nio/charset/Charset;)[B` | 0.5774 | 0.87 | 16.20 |
| `Landroid/os/PowerManager$WakeLock;.acquire:(J)V` | 0.5550 | 0.74 | 3.00 |
| `Ljava/lang/String;.valueOf:(Ljava/lang/Object;)Ljava/lang/String;` | 0.5389 | 76.78 | 578.93 |

Patterns across the top-20 lists:

- **No single feature is in the top 20 for all five test years**; the set of drifting features changes over time. Twelve features are in the top 20 for three of the five years. Examples: `Process.myPid` and the two `Handler.obtainMessage` overloads (2017, 2018, 2021), and `System.loadLibrary`, `DexClassLoader.loadClass`, `SocketImpl.<init>` and `DatagramSocket.getLocalPort` (2018–2020).
- **New Android APIs appear.** The `CancellationSignal` overloads of `ContentResolver.openFileDescriptor` and `ContentResolver.query` were almost never called in 2014–2016 (means 0.0006 and 0.03) and are common from 2019 on. They lead the 2020 and 2021 lists. This is drift caused by the Android platform itself changing.
- **Old patterns fade.** `DexClassLoader.loadClass` (dynamic code loading) and `Activity.startActivityForResult` are used *less* in later years.
- **Apps grow.** Generic calls such as `String.valueOf(Object)` (mean 77 → 579 by 2021) and `StringBuilder.append` are used far more, so later apps are larger and the raw counts shift upward.

## What this means for a model trained on 2014–2016

- The test years are not drawn from the training distribution, and the gap grows with time. 2017 and 2018 are fairly close to the training data (mean KS over all features ≈ 0.018–0.019, about the size of the gap between neighbouring years). 2019 and 2020 are further away, and **2021 is clearly the furthest** (mean KS 0.048 over all features and 0.076 over tested ones, the largest single-feature KS statistic, 0.67, and 314 features with KS > 0.1).
- Several strongly drifting features are API calls that barely existed in the training data. A model trained on 2014–2016 has learned almost nothing about them, and a `StandardScaler` fitted on 2014–2016 will map their later values to very large z-scores.
- So we expect the static models (Steps 4–6) to do best on 2017–2018 and to get worse towards 2021. Step 6 will check whether accuracy really follows this drift pattern. Step 7 tests whether retraining on more recent years reduces the drop.
- KS measures **feature drift** (changes in P(X)) only. It cannot show **concept drift** (changes in the link between features and the label); that shows up only as a drop in per-year performance, in Steps 6 and 7.

## How to reproduce

```bash
pip install -r requirements.txt   # needs scipy; matplotlib is used for the heatmap
python -m src.main                # Steps 1–2; about 2 minutes on the full data
```

Output files in `results/`:

| File | Content |
|------|---------|
| `step2_drift_mean_ks.csv` | 8 × 8 year × year mean KS statistic over all 1,848 features (3,000 rows per year) |
| `step2_drift_mean_ks_tested.csv` | 8 × 8 year × year mean KS statistic over the tested features only |
| `step2_drift_share_significant.csv` | 8 × 8 year × year uncorrected share of features with p < 0.05 |
| `step2_drift_pairs.csv` | one row per pair of years: rows per side, features tested, both KS means, uncorrected share |
| `step2_drift_mean_ks.png` | heatmap of the mean KS matrix (all features) |
| `step2_top_drifting_features.csv` | top 20 features per test year vs. 2014–2016, all rows (`compare_year`, `feature`, `ks_statistic`, `p_value`, `mean_reference`, `mean_compare`) |
| `step2_train_vs_test_summary.csv` | per test year: rows per side, features tested, mean KS over all / tested features, max KS, uncorrected share p < 0.05, features with KS > 0.1 |

The run is deterministic: the only randomness is the class-stratified subsample for the year × year matrix, seeded with `RANDOM_STATE = 42`.

## Fixes after review

The fixes for the accepted findings in `reviews/step2_review.md` (see its decision log):

- **R1 (sample size / significance):** added `max_rows_per_year: int | None = None` to `ks_drift`, `drift_matrix` and `top_drifting_features` (class-stratified: at most `max_rows_per_year // 2` rows per class and year, seeded with `RANDOM_STATE`). `run_drift_analysis` runs the year × year matrix with 3,000 rows per year, so every pair is 3,000 vs. 3,000. The train-vs-test comparison keeps all rows, and this report states the sizes. The KS statistic is now the main measure; the share of p < 0.05 is labelled as uncorrected (docstrings, the CSV column `share_p_below_alpha_uncorrected`, log lines and this report). The Benjamini–Hochberg correction was rejected by the lead and was not applied.
- **R2 (diluted mean):** the new `drift_pairs` reports, per pair, the number of features tested and the mean KS over tested features next to the mean over all features (`step2_drift_pairs.csv`, `step2_drift_mean_ks_tested.csv`). The train-vs-test summary has the same columns (via `tested_feature_mask`).
- **R3 (exact p-value path):** the pipeline calls `ks_2samp` with `method="asymp"` (`PIPELINE_KS_METHOD`), with no warning suppression on that path; Step 2 now takes 90.6 s instead of 205 s. The public functions got an optional `method` argument whose default stays scipy's `"auto"`, because the existing tests compare our p-values with a plain `ks_2samp(a, b)` call (exact p-values for small samples) and must pass unmodified. So the suppression of the "Exact calculation unsuccessful" warning is still needed, but only on the non-`asymp` path. Feature chunking was rejected by the lead and was not applied.
- **R4 (input checks):** `ValueError` for duplicate years (`drift_matrix` / `drift_pairs`, and both lists of `top_drifting_features`), compare years that overlap the reference years, a frame with no feature columns, and an `alpha` outside (0, 1]. `alpha = 1.0` stays allowed because an existing test uses it.
- **R5 (metadata guard):** `_checked_features` raises `ValueError` if `label`, `year`, `source_file` or `apkname` is among the features to test (guard 5); every public function uses it.
- **R6 (plan):** a "Step 2 additions" note in the Step 2 section of `PLAN.md` lists matplotlib, `run_drift_analysis`, the summary CSV, the heatmap, `max_rows_per_year` and the other new helpers and outputs.
- **R7 (clarity):** the 0.1 threshold is the named constant `LARGE_KS_THRESHOLD` with a comment explaining it; `plot_drift_heatmap` uses an explicit `Figure` with the Agg canvas instead of `matplotlib.use("Agg")` and `pyplot`; the imports in `src/main.py` are sorted.
- **T1/T2 (re-run failures, R4):** `ks_drift` now checks `years_a` and `years_b` with the shared `_checked_years` helper, so a duplicate year in either list raises `ValueError` instead of being silently de-duplicated (`test_r4_duplicate_years_raise[ks_drift_years_a]` / `[ks_drift_years_b]`).
