# pipeline_polars.py — Tapşırıq 5: təmizləmə + 4(a) Polars LazyFrame ilə; pandas ilə müqayisə və benchmark
# İstifadə: python pipeline_polars.py
import json
import statistics
import sys
import time
from datetime import date

import numpy as np
import pandas as pd
import polars as pl

from common import DEFAULT_CFG
from pipeline_pandas import clean_and_merge, pivot_city_month
from c02_customers_city import CITY_MAP

SID = DEFAULT_CFG["sid"]


def build_lazy(sid=SID, k=DEFAULT_CFG["outlier_k"], cutoff=date(2026, 12, 31)):
    # ---------- orders ----------
    o = pl.scan_csv(f"orders_{sid}.csv", null_values=["N/A"], schema_overrides={"amount": pl.Float64})
    o = (o.unique(keep="first", maintain_order=True)                       # 1. tam dublikat
          .filter(pl.col("amount").is_not_null())                          # 2. boş məbləğ
          .filter(pl.col("amount") >= 0)                                   # 3. mənfi məbləğ
          .with_columns(pl.col("order_date").str.to_date("%d.%m.%Y").alias("order_dt"))
          .filter(pl.col("order_dt") <= cutoff))                           # 4. 2027 tarixi
    la = pl.col("amount").log()                                            # 5. outlier: log-IQR
    q1, q3 = la.quantile(0.25, interpolation="linear"), la.quantile(0.75, interpolation="linear")
    o = o.filter(pl.col("amount") <= (q3 + k * (q3 - q1)).exp())
    o = o.with_columns(pl.col("status").str.strip_chars().str.to_lowercase())  # 6. status

    # ---------- customers ----------
    c = pl.scan_ndjson(f"customers_{sid}.jsonl")
    c = c.unique(subset="customer_id", keep="first", maintain_order=True)  # c1. təkrar müştəri
    d = pl.col("phone").str.replace_all(r"\D", "")
    local = (pl.when(d.str.starts_with("994")).then(d.str.slice(3))
               .when(d.str.starts_with("0")).then(d.str.slice(1)).otherwise(d))
    c = c.with_columns(
        pl.col("city").str.strip_chars().str.to_lowercase().replace_strict(CITY_MAP).alias("city"),  # c2
        pl.concat_str(pl.lit("+994"), local).alias("phone"),                                          # c3
    )

    # ---------- merge + 4(a) ----------
    j = o.join(c.select("customer_id", "city"), on="customer_id", how="inner", validate="m:1")
    agg = (j.filter(pl.col("status") == "completed")
            .group_by("city", pl.col("order_dt").dt.month().alias("ay"))
            .agg(pl.col("amount").sum().alias("gəlir")))
    return j, agg


def run_polars():
    _, agg = build_lazy()
    long = agg.collect()
    # pivot yalnız eager DataFrame-də mövcuddur; lazy hissə groupby-a qədərdir
    return long.pivot(on="ay", index="city", values="gəlir", aggregate_function="sum").sort("city")


def run_pandas():
    res = clean_and_merge(DEFAULT_CFG)
    return pivot_city_month(res["final"])


def timeit(fn, n=3):
    fn()  # isinmə (fayl keşi); ölçməyə daxil deyil
    ts = []
    for _ in range(n):
        t = time.perf_counter()
        fn()
        ts.append(time.perf_counter() - t)
    return ts


def main():
    import os
    os.makedirs("outputs", exist_ok=True)
    # ---- 1) nəticələr eynidirmi? ----
    pl_pv = run_polars()
    pd_pv = run_pandas()
    pl_df = pd.DataFrame(pl_pv.to_dict(as_series=False)).set_index("city")  # pyarrow tələb etmir
    pl_df.columns = [int(c) for c in pl_df.columns]
    pl_df = pl_df.sort_index(axis=1)
    pd_df = pd_pv.sort_index().sort_index(axis=1)
    assert list(pl_df.index) == list(pd_df.index) and list(pl_df.columns) == list(pd_df.columns)
    max_diff = float(np.abs(pl_df.values - pd_df.values).max())
    same = bool(np.allclose(pl_df.values, pd_df.values, atol=0.01))
    j, agg = build_lazy()
    n_polars = j.select(pl.len()).collect().item()
    n_pandas = len(clean_and_merge(DEFAULT_CFG)["final"])
    print(f"Sətir sayı  pandas={n_pandas}  polars={n_polars}  eynidir={n_pandas == n_polars}")
    print(f"Pivot eynidir (atol=0.01): {same}; maksimum fərq = {max_diff:.4f}")
    assert n_pandas == n_polars and same
    pl_pv.write_csv("outputs/pivot_city_month_polars.csv")

    # ---- 2) explain ----
    with open("outputs/polars_explain.txt", "w", encoding="utf-8") as f:
        f.write("=== NEOPTİMALLAŞDIRILMIŞ PLAN (explain(optimized=False)) ===\n")
        f.write(agg.explain(optimized=False))
        f.write("\n\n=== OPTİMALLAŞDIRILMIŞ PLAN (explain(optimized=True)) ===\n")
        f.write(agg.explain(optimized=True))
        f.write("\n")
    print("\n--- explain(optimized=True) ---")
    print(agg.explain(optimized=True))

    # ---- 3) benchmark ----
    tp = timeit(run_pandas)
    tl = timeit(run_polars)
    out = dict(pandas_runs_s=tp, polars_runs_s=tl,
               pandas_median_s=statistics.median(tp), polars_median_s=statistics.median(tl),
               pandas_mean_s=statistics.mean(tp), polars_mean_s=statistics.mean(tl),
               speedup_median=statistics.median(tp) / statistics.median(tl),
               pandas_version=pd.__version__, polars_version=pl.__version__,
               rows_final=n_polars, pivot_max_abs_diff=max_diff)
    with open("outputs/benchmark.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print("\n--- benchmark (oxu + təmizlə + merge + 4(a); 3 ölçmə) ---")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    sys.exit(main())
