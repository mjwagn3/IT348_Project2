# Independent check by the lead (not project code). Run from the project root.
import glob, numpy as np, pandas as pd
tot = None
for f in sorted(glob.glob("input_data/sampled_201[456]_*_api.csv")):
    s = pd.read_csv(f).drop(columns="apkname").sum()
    tot = s if tot is None else tot + s
print("all-zero features in 2014-2016:", int((tot == 0).sum()), "of", len(tot))
