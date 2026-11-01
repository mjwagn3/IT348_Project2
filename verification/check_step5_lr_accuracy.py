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
tr = yr <= 2016
p = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42)).fit(X[tr], y[tr])
pred = p.predict(X[~tr])
print(f"LR pooled 2017-2021: accuracy={accuracy_score(y[~tr], pred):.4f} f1={f1_score(y[~tr], pred):.4f} n={(~tr).sum()}")
