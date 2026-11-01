# Independent check of the Step 5 pooled LR accuracy (no project code).
import glob, re, numpy as np, pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
X, y, yr = [], [], []
for f in sorted(glob.glob("input_data/sampled_*_api.csv")):
    m = re.search(r"sampled_(\d{4})_(benign|malware)_api", f)
    d = pd.read_csv(f).iloc[:, 1:].astype(np.float32)
    X.append(d); y += [int(m[2] == "malware")] * len(d); yr += [int(m[1])] * len(d)
X = pd.concat(X, ignore_index=True); y = np.array(y); yr = np.array(yr)
tr = yr <= 2019
p = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42)).fit(X[tr], y[tr])
pred = p.predict(X[~tr])
m = yr == 2020
print("expanding LR 2014-2019 -> 2020:", f"{accuracy_score(y[m], p.predict(X[m])):.4f}", "train rows", tr.sum())
