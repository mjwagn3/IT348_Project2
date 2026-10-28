# Step 2: Drift Analysis (Handle Data Drift)

All numbers below come from a real run of `python -m src.main` on the 16 CSV files in `input_data/` (2026-10-28, Python 3.12.10, scipy 1.18.1, matplotlib 3.11.1). The run writes every table below to `results/`. Step 2 took **205 s** of the run (about 4 minutes for the whole command, including the 25 s Step 1 load).

## How drift was measured

**Test.** For every feature, the two-sample **Kolmogorov–Smirnov (KS) test** (`scipy.stats.ks_2samp`, two-sided, default `method="auto"`) compares the distribution of that API-call count in one sample of apps with its distribution in another. The KS statistic is the largest gap between the two empirical CDFs. It runs from 0 (same distribution) to 1 (no overlap at all). The p-value tests the null hypothesis "same distribution". The threshold is **alpha = 0.05**.

**Features tested.** All 1,848 API-call columns from `get_feature_columns`. `label`, `year`, `source_file` and `apkname` are never tested. Malware and goodware rows are pooled within each year; every year is 50/50 balanced, so the class mix is the same in every sample.

**Samples compared** (code in `src/drift.py`, called from `src/main.py`):

1. **Year × year** (`drift_matrix`): every pair of years 2014–2021 (28 pairs), each year's rows against the other's (18,000 rows for 2014–2018, 3,000 for 2019–2021). Two summaries per pair: the **mean KS statistic over all 1,848 features**, and the **share of features with p < 0.05**.
2. **Training years vs. each test year** (`top_drifting_features`): the pooled training years 2014–2016 (54,000 rows) against each of 2017, 2018, 2019, 2020 and 2021 on its own. Features are ranked by KS statistic, and the mean count in each sample shows the direction of the change.

**Constant features.** A feature that is constant **and equal** in both samples cannot drift, so it gets statistic 0 and p-value 1 without calling scipy (as `PLAN.md` specifies). These features still count in the averages (as 0 / not significant). 652 of the 1,848 features are zero in every one of the 99,000 apps, and 684–743 features are constant-and-equal in each training-vs-test comparison. So the mean KS statistic is diluted by about 40% unused features. It is useful for comparing years with each other, not as an absolute size of drift.

**Full data, no subsampling.** KS was run on all rows. The optional `max_rows_per_year` subsample from `PLAN.md` was not needed and was not added.

**Leakage guard 7.** This analysis reads every year, including the test years, so it is **for reporting only**. No drift result is used to select, drop or weight features or to choose models. Steps 3–7 use all 1,848 features. `drift.py` is imported only by `main.py`.

## Which years differ the most (year × year)

Mean KS statistic over all 1,848 features (`results/step2_drift_mean_ks.csv`, heatmap in `results/step2_drift_mean_ks.png`):

| year | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 |
|------|------|------|------|------|------|------|------|------|
| **2014** | 0 | 0.0139 | 0.0222 | 0.0259 | 0.0263 | 0.0313 | 0.0373 | **0.0523** |
| **2015** | 0.0139 | 0 | 0.0143 | 0.0195 | 0.0193 | 0.0257 | 0.0325 | 0.0504 |
| **2016** | 0.0222 | 0.0143 | 0 | 0.0154 | 0.0167 | 0.0257 | 0.0313 | 0.0443 |
| **2017** | 0.0259 | 0.0195 | 0.0154 | 0 | 0.0140 | 0.0273 | 0.0320 | 0.0477 |
| **2018** | 0.0263 | 0.0193 | 0.0167 | 0.0140 | 0 | 0.0170 | 0.0242 | 0.0445 |
| **2019** | 0.0313 | 0.0257 | 0.0257 | 0.0273 | 0.0170 | 0 | 0.0142 | 0.0394 |
| **2020** | 0.0373 | 0.0325 | 0.0313 | 0.0320 | 0.0242 | 0.0142 | 0 | 0.0300 |
| **2021** | **0.0523** | 0.0504 | 0.0443 | 0.0477 | 0.0445 | 0.0394 | 0.0300 | 0 |

Share of the 1,848 features with KS p < 0.05 (`results/step2_drift_share_significant.csv`):

| year | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 |
|------|------|------|------|------|------|------|------|------|
| **2014** | 0 | 0.206 | 0.239 | 0.240 | 0.250 | 0.225 | 0.246 | 0.257 |
| **2015** | 0.206 | 0 | 0.204 | 0.238 | 0.242 | 0.210 | 0.231 | 0.247 |
| **2016** | 0.239 | 0.204 | 0 | 0.250 | 0.243 | 0.206 | 0.243 | 0.252 |
| **2017** | 0.240 | 0.238 | 0.250 | 0 | 0.196 | 0.210 | 0.233 | 0.254 |
| **2018** | 0.250 | 0.242 | 0.243 | 0.196 | 0 | 0.183 | 0.230 | 0.250 |
| **2019** | 0.225 | 0.210 | 0.206 | 0.210 | 0.183 | 0 | 0.174 | 0.212 |
| **2020** | 0.246 | 0.231 | 0.243 | 0.233 | 0.230 | 0.174 | 0 | 0.161 |
| **2021** | 0.257 | 0.247 | 0.252 | 0.254 | 0.250 | 0.212 | 0.161 | 0 |

What the matrices show:

- **Drift grows with the time gap.** The mean KS statistic is lowest for neighbouring years (0.014 for 2014/15, 2015/16, 2017/18 and 2019/20) and rises steadily as the gap grows. Along the 2014 row it goes 0.014 → 0.022 → 0.026 → 0.026 → 0.031 → 0.037 → 0.052.
- **The most different pair is 2014 vs. 2021** (mean KS 0.0523, and 25.7% of features significant, the highest share in the matrix), followed by 2015 vs. 2021 (0.0504).
- **2021 is the most different year overall.** Its mean KS to every year from 2014 to 2019 (0.039–0.052) is higher than that of any pair without 2021 (the largest of those is 2014 vs. 2020, 0.037). Even its nearest year, 2020, is 0.030 away, about twice the usual neighbour gap of 0.014.
- **The share of significant features is less informative here.** It sits around 16–26% for every pair because, with thousands of rows, the KS test flags even tiny differences. It is also lower for pairs with the 3,000-row years 2019–2021 (less statistical power), which is why 2019/2020 (0.174) and 2020/2021 (0.161) look "closer" than the 18,000-row neighbours. The mean KS statistic, which measures the size of the change rather than its significance, is the better guide.

## Training years (2014–2016) vs. each test year

Summary over all 1,848 features (`results/step2_train_vs_test_summary.csv`):

| Test year | Mean KS | Max KS | Share of features with p < 0.05 | Features with KS > 0.1 |
|-----------|---------|--------|---------------------------------|------------------------|
| 2017 | 0.0184 | 0.3056 | 0.244 | 103 |
| 2018 | 0.0187 | 0.3149 | 0.244 | 115 |
| 2019 | 0.0256 | 0.3828 | 0.208 | 153 |
| 2020 | 0.0322 | 0.4421 | 0.235 | 220 |
| 2021 | 0.0480 | 0.6698 | 0.250 | 314 |

The drift from the training data rises every year: the mean KS statistic more than doubles from 2017 to 2021, the strongest single feature goes from 0.31 to 0.67, and the number of features with a KS statistic above 0.1 triples (103 → 314).

## The features that drift most

Top 5 features per test year, from `results/step2_top_drifting_features.csv` (which holds the top 20 per year). "Mean" is the average call count per app in the 2014–2016 training data and in the test year. Every p-value in the top-20 lists is below 1e-212 (69 of the 100 rows underflow to 0.0).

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

- The test years are not drawn from the training distribution, and the gap grows with time. 2017 and 2018 are fairly close to the training data (mean KS ≈ 0.018–0.019, similar to the gap between neighbouring training years). 2019 and 2020 are further away, and **2021 is clearly the furthest** (mean KS 0.048, the largest single-feature KS statistic, 0.67, and 314 features with KS > 0.1).
- Several strongly drifting features are API calls that barely existed in the training data. A model trained on 2014–2016 has learned almost nothing about them, and a `StandardScaler` fitted on 2014–2016 will map their later values to very large z-scores.
- So we expect the static models (Steps 4–6) to do best on 2017–2018 and to get worse towards 2021. Step 6 will check whether accuracy really follows this drift pattern. Step 7 tests whether retraining on more recent years reduces the drop.
- KS measures **feature drift** (changes in P(X)) only. It cannot show **concept drift** (changes in the link between features and the label); that shows up only as a drop in per-year performance, in Steps 6 and 7.

## How to reproduce

```bash
pip install -r requirements.txt   # needs scipy; matplotlib is used for the heatmap
python -m src.main                # Steps 1–2; about 4 minutes on the full data
```

Output files in `results/`:

| File | Content |
|------|---------|
| `step2_drift_mean_ks.csv` | 8 × 8 year × year mean KS statistic |
| `step2_drift_share_significant.csv` | 8 × 8 year × year share of features with p < 0.05 |
| `step2_drift_mean_ks.png` | heatmap of the mean KS matrix |
| `step2_top_drifting_features.csv` | top 20 features per test year vs. 2014–2016 (`compare_year`, `feature`, `ks_statistic`, `p_value`, `mean_reference`, `mean_compare`) |
| `step2_train_vs_test_summary.csv` | per test year: mean KS, max KS, share p < 0.05, features with KS > 0.1 |

The run is deterministic: no sampling or randomness is involved.
