"""Run the whole chain: respondent file -> weighted share of AI users (main) and of frequent users (side), with every switch.

Usage: python3 code/run_all.py <inputs folder> [--settings code/settings.json] [--out out] [--file respondents.csv]

The inputs folder must hold the respondent file (csv or Stata .dta). Results go to <out>/result.json, <out>/variants.tsv and
<out>/choices.tsv. Never run on the authors' data: only on made-up files (code/make_fake.py).
"""
import argparse
import itertools
import json
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ai_share  # noqa: E402

PLACES = {
    "SAMPLE": "p. 5: 9,835 completed, 9,410 fully usable; the test for usable is not printed",
    "USE_SOURCE": "p. 5 (six application types, aggregated) and Table 2 ('uses at least one AI tool'); Figure 1 names one question",
    "NEVER_CODE": "Table 2: 0 = never, 4 = always",
    "MAX_CODE": "Table 2: 0 = never, 4 = always; every code outside NEVER_CODE..MAX_CODE and every blank is missing (the missing codes are not printed; negative codes are a guess from the custom of IAB files)",
    "FREQUENT_CODES": "p. 9 and Figure 1: often or always",
    "MISSING": "not printed",
    "WEIGHT": "p. 5 to 6: two-stage post-stratification weight trimmed at the 99th percentile; notes of Figures 1 and 2",
    "TRIM_PCTL": "p. 6: 99th percentile; the rows over which the percentile is taken are not printed (trim_here uses the SAMPLE rows, before the MISSING rule)",
    "TRIM_RESCALE": "not printed",
    "AGGREGATION": "p. 5: frequencies 'are then aggregated'; rule not printed (side number only)",
}
ALTERNATIVES = {
    "SAMPLE": ["fully_usable", "all_completed"],
    "USE_SOURCE": ["applications", "overall_item"],
    "MISSING": ["drop_if_all_missing", "missing_as_never", "drop_if_any_missing"],
    "WEIGHT": ["file_trimmed", "trim_here", "raw", "none"],
    "AGGREGATION": ["max", "mean_rounded", "overall_item"],
}


def load(inputs, name):
    path = os.path.join(inputs, name)
    if not os.path.exists(path):
        sys.exit(f"STOP: input file {name} not found in the inputs folder")
    if path.endswith(".dta"):
        return pd.read_stata(path, convert_categoricals=False)
    return pd.read_csv(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs")
    ap.add_argument("--settings", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.json"))
    ap.add_argument("--out", default="out")
    ap.add_argument("--file", default="respondents.csv")
    a = ap.parse_args()
    s = json.load(open(a.settings))
    df = load(a.inputs, a.file)
    need = [s["columns"][k] for k in ("id", "usable_flag", "weight_trimmed", "weight_raw", "overall_item")] + s["columns"]["app_items"]
    missing = [c for c in need if c not in df.columns]
    if missing:
        sys.exit(f"STOP: columns missing in the respondent file: {missing}")
    os.makedirs(a.out, exist_ok=True)

    main_res = ai_share.compute(df, s)
    main_res["settings"] = {k: s[k] for k in PLACES}
    json.dump(main_res, open(os.path.join(a.out, "result.json"), "w"), indent=1)

    rows = []
    for key, opts in ALTERNATIVES.items():
        for o in opts:
            t = dict(s)
            t[key] = o
            r = ai_share.compute(df, t)
            rows.append({"switch": key, "value": o, "default": o == s[key], "rows_in_base": r["rows_in_base"],
                         "share_any_ai_use": round(r["share_any_ai_use"], 6), "share_often_always": round(r["share_often_always"], 6)})
    pd.DataFrame(rows).to_csv(os.path.join(a.out, "variants.tsv"), sep="\t", index=False)

    ch = [{"switch": k, "default": json.dumps(s[k]), "alternatives": "|".join(ALTERNATIVES.get(k, [])), "place_in_paper": v}
          for k, v in PLACES.items()]
    pd.DataFrame(ch).to_csv(os.path.join(a.out, "choices.tsv"), sep="\t", index=False)
    print(f"share of AI users (weighted): {main_res['share_any_ai_use']:.4f}  base {main_res['rows_in_base']} rows")
    print(f"share often or always (side, rule '{s['AGGREGATION']}'): {main_res['share_often_always']:.4f}")


if __name__ == "__main__":
    main()
