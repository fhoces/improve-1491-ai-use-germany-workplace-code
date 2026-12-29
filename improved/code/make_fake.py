"""Write a made-up respondent file shaped like the DiWaBe 2.0 file the paper describes, and its known truth.

Usage: python3 code/make_fake.py <out folder for respondents.csv> <out path for truth json> [seed]

Shape taken from the paper (Section 3.1): 9,835 completed interviews, 9,410 fully usable; strata skill x age x firm size
(three levels each); six application items on a five-point scale 0 = never to 4 = always (Table 2); a raw and a trimmed
post-stratification weight. Missing answers carry negative codes, as in IAB survey files. Every share and probability below
is invented: none is a number printed in the paper. Made-up data never count as a result.
"""
import json
import os
import sys

import numpy as np
import pandas as pd

N_ALL, N_USABLE = 9835, 9410
POP = {"skill": [0.33, 0.50, 0.17], "agegrp": [0.30, 0.34, 0.36], "fsize": [0.42, 0.23, 0.35]}   # invented
SAMP = {"skill": [0.10, 0.38, 0.52], "agegrp": [0.33, 0.36, 0.31], "fsize": [0.20, 0.37, 0.43]}  # invented, high skill oversampled
P_USE_SKILL = [0.42, 0.60, 0.80]   # invented
AGE_SHIFT = [0.08, 0.0, -0.10]     # invented
FREQ_P = [0.36, 0.30, 0.22, 0.12]  # invented: max frequency 1..4 among users
N_ALL_MISSING = 37                 # usable persons who answered none of the six items (invented)


def main(out_dir, truth_path, seed=20261229):
    rng = np.random.default_rng(seed)
    n = N_ALL
    d = pd.DataFrame({"rid": np.arange(500001, 500001 + n)})
    d["betr_id"] = rng.integers(10000, 12500, n)
    d["sex"] = rng.choice([1, 2], n, p=[0.55, 0.45])
    for k in ["skill", "agegrp", "fsize"]:
        d[k] = rng.choice([1, 2, 3], n, p=SAMP[k])
    d["gebj"] = np.where(d.agegrp == 1, rng.integers(1990, 2008, n),
                         np.where(d.agegrp == 2, rng.integers(1975, 1990, n), rng.integers(1959, 1975, n)))
    d["mode"] = rng.choice(["CAWI", "CATI"], n, p=[0.76, 0.24])

    # weights: base weight with a heavy tail (firm design weights), then cell adjustment to invented population margins
    base = rng.lognormal(0.0, 0.55, n)
    heavy = rng.random(n) < 0.012
    base[heavy] *= rng.uniform(6, 14, heavy.sum())
    adj = np.ones(n)
    for k in ["skill", "agegrp", "fsize"]:
        adj *= np.array(POP[k])[d[k] - 1] / np.array(SAMP[k])[d[k] - 1]
    raw = base * adj
    raw = raw * 29_000_000 / raw.sum()
    cap = np.percentile(raw, 99)                       # trimmed on all completed interviews
    trim = np.minimum(raw, cap)
    trim = trim * raw.sum() / trim.sum()
    d["w_ps"] = raw
    d["w_ps_trim"] = trim

    # latent AI use: heavy-weight rows use AI less, so trimming moves the share
    p = np.array(P_USE_SKILL)[d.skill - 1] + np.array(AGE_SHIFT)[d.agegrp - 1]
    p = np.where(heavy, p - 0.30, p)
    usable = np.zeros(n, dtype=int)
    usable[rng.choice(n, N_USABLE, replace=False)] = 1
    p = np.where(usable == 0, p + 0.15, p)            # break-offs differ, so the filter matters
    user = (rng.random(n) < np.clip(p, 0.02, 0.98)).astype(int)
    maxf = np.where(user == 1, rng.choice([1, 2, 3, 4], n, p=FREQ_P), 0)

    items = np.zeros((n, 6), dtype=int)
    for i in range(n):
        if user[i]:
            k = rng.integers(1, 5)
            apps = rng.choice(6, k, replace=False)
            items[i, apps] = rng.integers(1, maxf[i] + 1, k)
            items[i, apps[0]] = maxf[i]
    # item missing: only on items equal to 0, so a user keeps a valid answer above never
    miss = (rng.random((n, 6)) < 0.04) & (items == 0)
    items = np.where(miss, rng.choice([-9, -8], (n, 6)), items)
    # persons with all six missing: non-users only among usable rows, chosen at random
    allmiss = np.zeros(n, dtype=bool)
    cand = np.flatnonzero((usable == 1) & (user == 0))
    allmiss[rng.choice(cand, N_ALL_MISSING, replace=False)] = True
    items[allmiss] = -9
    # break-offs: the later items are blank
    brk = usable == 0
    cols = [f"KI_Anw_{j}" for j in range(1, 7)]
    for j, c in enumerate(cols):
        d[c] = items[:, j].astype(float)
    d.loc[brk & (rng.random(n) < 0.5), cols[3:]] = np.nan
    overall = np.where(rng.random(n) < 0.02, -9, maxf).astype(float)
    overall[allmiss] = -9
    d["KI_Haeuf"] = overall
    d["usable"] = usable

    order = ["rid", "betr_id", "sex", "gebj", "skill", "agegrp", "fsize", "mode"] + cols + ["KI_Haeuf", "usable", "w_ps", "w_ps_trim"]
    os.makedirs(out_dir, exist_ok=True)
    d[order].to_csv(os.path.join(out_dir, "respondents.csv"), index=False)

    keep = (usable == 1) & ~allmiss
    w = trim[keep]
    truth = {
        "_what": "Known truth of the made-up file, from the generator's latent use status and the trimmed weight. Not a printed number.",
        "seed": seed,
        "share_any_ai_use": float((user[keep] * w).sum() / w.sum()),
        "share_often_always": float((np.isin(maxf[keep], [3, 4]) * w).sum() / w.sum()),
        "rows_in_base": int(keep.sum()),
    }
    with open(truth_path, "w") as f:
        json.dump(truth, f, indent=1)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit("usage: make_fake.py <out folder> <truth json> [seed]")
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 20261229)
