"""Checks of the chain. Usage: python3 test/run_tests.py <made-up inputs folder> <truth json> <checks out path>

1. A 12-row hand-made file whose shares are worked out by hand below.
2. The made-up file of code/make_fake.py against the truth its generator wrote (latent use status, not the item columns).
3. Planted errors that must FAIL check 2: wrong filter, no weight, untrimmed weight, 'rarely' as non-use, missing codes as use.
4. A consistency check on values the paper prints (Figure 1, Table 2, abstract). This is the only place printed numbers appear.
"""
import copy
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "code"))
import ai_share  # noqa: E402

S = json.load(open(os.path.join(os.path.dirname(HERE), "code", "settings.json")))
lines, fails = [], 0


def check(name, got, want, tol=1e-9, expect_fail=False):
    global fails
    ok = abs(got - want) <= tol
    passed = (not ok) if expect_fail else ok
    tag = "PASSED" if passed else "FAILED"
    what = "planted error caught" if expect_fail else "match"
    lines.append(f"{tag}\t{name}\tours={got:.6f}\twanted={want:.6f}\t({what} test)")
    fails += 0 if passed else 1


def hand_file():
    m = -9
    rows = [  # usable, six items, weight
        (1, [0, 0, 0, 0, 0, 0], 1), (1, [1, 0, 0, 0, 0, 0], 2), (1, [0, 3, 0, m, 0, 0], 1), (1, [m] * 6, 5),
        (1, [0, -8, 0, 0, 0, 0], 1), (0, [4, 0, 0, 0, 0, 0], 10), (1, [0, 0, 0, 0, 0, 4], 3), (1, [2, 2, 0, 0, 0, 0], 1),
        (1, [0, 0, 0, 0, 0, 0], 2), (1, [np.nan, 0, 0, 0, 0, 0], 1), (0, [0] * 6, 1), (1, [0, 0, 1, 0, 0, 0], 1)]
    d = pd.DataFrame([[i + 1, u] + it + [max([x for x in it if x == x] + [m]), w, w] for i, (u, it, w) in enumerate(rows)],
                     columns=["rid", "usable"] + [f"KI_Anw_{j}" for j in range(1, 7)] + ["KI_Haeuf", "w_ps_trim", "w_ps"])
    return d


# 1. hand-made: base = rows 1,2,3,5,7,8,9,10,12, weights sum 13; users rows 2,3,7,8,12 weights 8; often/always rows 3,7 weights 4
r = ai_share.compute(hand_file(), S)
check("hand file: share of AI users = 8/13", r["share_any_ai_use"], 8 / 13)
check("hand file: share often or always = 4/13", r["share_often_always"], 4 / 13)
check("hand file: rows in base = 9", r["rows_in_base"], 9)

# 2. made-up file against its generator's truth
df = pd.read_csv(os.path.join(sys.argv[1], "respondents.csv"))
truth = json.load(open(sys.argv[2]))
r = ai_share.compute(df, S)
check("made-up file: share of AI users", r["share_any_ai_use"], truth["share_any_ai_use"])
check("made-up file: share often or always (rule max)", r["share_often_always"], truth["share_often_always"])
check("made-up file: rows in base", r["rows_in_base"], truth["rows_in_base"])


# 3. planted errors
def planted(name, settings=None, patch=None):
    s = copy.deepcopy(S if settings is None else settings)
    saved = {}
    if patch:
        for k, f in patch.items():
            saved[k] = getattr(ai_share, k)
            setattr(ai_share, k, f)
    try:
        got = ai_share.compute(df, s)["share_any_ai_use"]
    finally:
        for k, f in saved.items():
            setattr(ai_share, k, f)
    check(f"planted: {name}", got, truth["share_any_ai_use"], expect_fail=True)


planted("wrong filter, all 9,835 completed interviews", dict(S, SAMPLE="all_completed"))
planted("no weight", dict(S, WEIGHT="none"))
planted("untrimmed raw weight", dict(S, WEIGHT="raw"))
orig_user = ai_share.user_indicator
planted("'rarely' counted as non-use",
        patch={"user_indicator": lambda items, s: orig_user(items, dict(s, NEVER_CODE=s["NEVER_CODE"] + 1)).where(
            items.notna().any(axis=1))})
planted("missing codes counted as use (any answer other than never)",
        patch={"_valid": lambda v, s: v.astype(float),
               "user_indicator": lambda items, s: (items.ne(s["NEVER_CODE"]) & items.notna()).any(axis=1).astype(float)})

# 4. printed values only (Figure 1 p. 9, Table 2 p. 13, abstract)
fig1 = {"never": 35.65, "rarely_sometimes": 44.76, "often_always": 19.59}
check("printed: Figure 1 shares sum to 100", sum(fig1.values()), 100.0, tol=0.011)
use = 100 - fig1["never"]
check("printed: 100 - never (64.35) rounds to the abstract's 64", round(use), 64, tol=0)
check("printed: 100 - never within 4 percent of Table 2 mean 0.644", abs(use / 64.4 - 1), 0.0, tol=0.04)
check("printed: often/always 19.59 rounds to the abstract's 20", round(fig1["often_always"]), 20, tol=0)

with open(sys.argv[3], "w") as f:
    f.write("\n".join(lines) + f"\n{len(lines) - fails} of {len(lines)} checks passed\n")
print("\n".join(lines))
print(f"{len(lines) - fails} of {len(lines)} checks passed")
sys.exit(1 if fails else 0)
