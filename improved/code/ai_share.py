"""Weighted share of employees who use AI at work, from DiWaBe 2.0 respondent records.

Written by the census project from ZEW Discussion Paper 26-001 (January 2026), Section 3.1 and 3.2, Figure 1 and Table 2.
Never run on the authors' data. Every open choice is a switch in settings.json.
"""
import numpy as np
import pandas as pd


def _valid(values, s):
    """Answers inside the scale; anything else (negative codes, blanks) is missing."""
    v = values.astype(float)
    return v.where((v >= s["NEVER_CODE"]) & (v <= s["MAX_CODE"]))


def base_rows(df, s):
    c = s["columns"]
    if s["SAMPLE"] == "fully_usable":
        return df[df[c["usable_flag"]] == 1].copy()
    if s["SAMPLE"] == "all_completed":
        return df.copy()
    raise ValueError("SAMPLE must be fully_usable or all_completed")


def use_items(df, s):
    c = s["columns"]
    if s["USE_SOURCE"] == "applications":
        cols = c["app_items"]
    elif s["USE_SOURCE"] == "overall_item":
        cols = [c["overall_item"]]
    else:
        raise ValueError("USE_SOURCE must be applications or overall_item")
    return pd.DataFrame({k: _valid(df[k], s) for k in cols}, index=df.index)


def user_indicator(items, s):
    """1 if any valid answer is above never; NaN if the person leaves the base under the MISSING rule."""
    above = (items > s["NEVER_CODE"]).where(items.notna())
    n_valid = items.notna().sum(axis=1)
    any_use = (above == True).any(axis=1).astype(float)  # noqa: E712
    rule = s["MISSING"]
    if rule == "drop_if_all_missing":
        any_use[n_valid == 0] = np.nan
    elif rule == "drop_if_any_missing":
        any_use[n_valid < items.shape[1]] = np.nan
    elif rule == "missing_as_never":
        pass
    else:
        raise ValueError("MISSING must be drop_if_all_missing, drop_if_any_missing or missing_as_never")
    return any_use


def frequency_level(df, s):
    """Overall frequency 0..4 for the side number (20 percent); the rule is a switch, the paper does not print it."""
    c = s["columns"]
    agg = s["AGGREGATION"]
    if agg == "overall_item":
        return _valid(df[c["overall_item"]], s)
    items = pd.DataFrame({k: _valid(df[k], s) for k in c["app_items"]}, index=df.index)
    if agg == "max":
        return items.max(axis=1, skipna=True)
    if agg == "mean_rounded":
        # rounded mean over the applications used (items above never); 0 when none is used
        used = items.where(items > s["NEVER_CODE"])
        return np.floor(used.mean(axis=1, skipna=True) + 0.5).fillna(s["NEVER_CODE"]).where(items.notna().any(axis=1))
    raise ValueError("AGGREGATION must be max, mean_rounded or overall_item")


def weights(base, s):
    c = s["columns"]
    w = s["WEIGHT"]
    if w == "file_trimmed":
        return base[c["weight_trimmed"]].astype(float)
    if w == "none":
        return pd.Series(1.0, index=base.index)
    if w == "trim_here":
        raw = base[c["weight_raw"]].astype(float)
        cap = np.percentile(raw, s["TRIM_PCTL"])
        t = raw.clip(upper=cap)
        if s["TRIM_RESCALE"]:
            t = t * raw.sum() / t.sum()
        return t
    if w == "raw":
        return base[c["weight_raw"]].astype(float)
    raise ValueError("WEIGHT must be file_trimmed, trim_here, raw or none")


def wshare(x, w):
    keep = x.notna() & w.notna()
    return float((x[keep] * w[keep]).sum() / w[keep].sum())


def compute(df, s):
    base = base_rows(df, s)
    w = weights(base, s)
    user = user_indicator(use_items(base, s), s)
    lvl = frequency_level(base, s)
    lvl = lvl.where(user.notna())
    lvl[(user == 0)] = s["NEVER_CODE"]
    never = (lvl == s["NEVER_CODE"]).astype(float).where(lvl.notna())
    freq = lvl.isin(s["FREQUENT_CODES"]).astype(float).where(lvl.notna())
    mid = 1.0 - never - freq
    return {
        "rows_in_file": int(len(df)),
        "rows_in_sample": int(len(base)),
        "rows_in_base": int(user.notna().sum()),
        "sum_of_weights_in_base": float(w[user.notna()].sum()),
        "share_any_ai_use": wshare(user, w),
        "share_never": wshare(never, w),
        "share_rarely_sometimes": wshare(mid.where(lvl.notna()), w),
        "share_often_always": wshare(freq, w),
    }
