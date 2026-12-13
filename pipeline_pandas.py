# pipeline_pandas.py — Tapşırıq 2, 3, 4: təmizləmə, birləşdirmə, analitika (pandas)
# İstifadə: python pipeline_pandas.py                      (susmaya görə qaydalar)
#           python pipeline_pandas.py --outlier-max 1000   (müdafiədə qaydanı dəyişmək üçün)
import argparse
import copy
import json
import os
import re

import numpy as np
import pandas as pd

from common import DEFAULT_CFG, load_raw
from steps import CUSTOMER_STEPS, ORDER_STEPS


def run_steps(df, steps, cfg, table, log):
    for st in steps:
        before = len(df)
        df, affected, reason = st.apply(df, cfg)
        log.append({"addım": f"{table}: {st.NAME}", "əvvəl_sətir": before, "sonra_sətir": len(df),
                    "təsir_edən_sətir": affected, "səbəb": reason})
    return df


def clean_and_merge(cfg, orders_raw=None, cust_raw=None, keep_snapshots=False):
    """Oxu -> təmizlə -> birləşdir. Benchmark üçün də bu funksiya çağırılır."""
    if orders_raw is None:
        orders_raw, cust_raw = load_raw(cfg["sid"])
    log, snaps = [], {}
    cfg = copy.deepcopy(cfg)

    orders = orders_raw
    # outlier addımından əvvəlki vəziyyəti həssaslıq analizi üçün saxla
    for st in ORDER_STEPS:
        if keep_snapshots and st.__name__.endswith("s05_orders_outliers"):
            snaps["before_outliers"] = orders.copy()
        orders = run_steps(orders, [st], cfg, "orders", log)
    cust = run_steps(cust_raw, CUSTOMER_STEPS, cfg, "customers", log)

    # --- birləşdirmə ---
    n_before = len(orders)
    merged = orders.merge(cust[["customer_id", "city"]], on="customer_id",
                          how="left", validate="m:1", indicator=True)
    orphans = merged[merged["_merge"] == "left_only"]
    n_orph = len(orphans)
    if cfg["orphans"] == "keep":
        merged["city"] = merged["city"].fillna("Naməlum")
        final = merged
        reason = (f"[Düzgünlük] müştərisi tapılmayan {n_orph} sifariş (customer_id müştəri cədvəlində yox) "
                  "city='Naməlum' ilə saxlanıldı")
    else:
        final = merged[merged["_merge"] == "both"]
        reason = (f"[Düzgünlük] müştərisi tapılmayan {n_orph} sifariş (customer_id müştəri cədvəlində yox) "
                  "analitikadan çıxarıldı, orphan_orders.csv-yə karantinə qoyuldu: şəhərə aid edilə bilməz, "
                  "amma silinmir ki, mənbə problemi izlənsin")
    final = final.drop(columns="_merge")
    log.append({"addım": "merge: orders ⟕ customers (validate=m:1, indicator=True)",
                "əvvəl_sətir": n_before, "sonra_sətir": len(final),
                "təsir_edən_sətir": n_orph, "səbəb": reason})
    return dict(orders=orders, cust=cust, final=final, orphans=orphans, log=log, snaps=snaps, cfg=cfg,
                cust_raw=cust_raw, orders_raw=orders_raw)


def pivot_city_month(final):
    """4(a): şəhər × ay gəlir (yalnız completed)."""
    c = final[final["status"] == "completed"].copy()
    c["ay"] = c["order_dt"].dt.month
    pv = c.pivot_table(index="city", columns="ay", values="amount", aggfunc="sum", fill_value=0.0)
    return pv.round(2)


def median_gap_days(df):
    """4(b): müştərinin 1-ci və 2-ci sifarişi arasındakı günlərin medianı."""
    g = df.sort_values(["customer_id", "order_dt", "order_id"]).copy()
    g["rn"] = g.groupby("customer_id").cumcount()
    first = g[g["rn"] == 0].set_index("customer_id")["order_dt"]
    second = g[g["rn"] == 1].set_index("customer_id")["order_dt"]
    gap = (second - first.loc[second.index]).dt.days
    return float(gap.median()), int(len(gap)), float(gap.mean())


def top_month_city(pv):
    month_tot = pv.sum(axis=0)
    city_tot = pv.sum(axis=1)
    stacked = pv.stack()
    cell = stacked.idxmax()
    return dict(top_month=int(month_tot.idxmax()), top_month_rev=float(month_tot.max()),
                top_city=str(city_tot.idxmax()), top_city_rev=float(city_tot.max()),
                top_cell_city=str(cell[0]), top_cell_month=int(cell[1]), top_cell_rev=float(stacked.max()))


def quality_dimensions(orders_raw, cust_raw, res):
    """Altı ölçü: xam datada, addımlardan MÜSTƏQİL hesablanır (çarpaz yoxlama)."""
    o, c = orders_raw, cust_raw
    amt = pd.to_numeric(o["amount"], errors="coerce")
    dt = pd.to_datetime(o["order_date"], format="%d.%m.%Y", errors="coerce")
    rows = []

    def add(dim, problem, count, how):
        rows.append({"ölçü": dim, "problem": problem, "say": count, "necə_yoxlanıb": how})

    add("Tamlıq", "orders.amount boş/'N/A'", int(amt.isna().sum()), "isna().sum()")
    add("Tamlıq", "customers.email boş", int(c["email"].isna().sum()), "isna().sum() (silinmir: kritik sahə deyil)")
    add("Unikallıq", "orders tam dublikat sətir", int(o.duplicated().sum()), "duplicated().sum()")
    add("Unikallıq", "customers təkrar customer_id", int(c["customer_id"].duplicated().sum()),
        "customer_id.duplicated().sum()")
    add("Düzgünlük", "orders.amount < 0", int((amt < 0).sum()), "(amount < 0).sum()")
    cust_ids = set(c["customer_id"])
    add("Düzgünlük", "orders.customer_id müştəri cədvəlində yoxdur (orphan, təkrarsız sifariş)",
        int((~o.drop_duplicates()["customer_id"].isin(cust_ids)).sum()), "isin() / merge indicator")
    add("Ardıcıllıq", "status: 'Completed' vs 'completed'", int((o["status"] != o["status"].str.lower()).sum()),
        "status.value_counts()")
    add("Ardıcıllıq", "city: eyni şəhərin fərqli yazılışı (sətir sayı kanonik olmayan)",
        int((~c["city"].isin(["Bakı", "Gəncə", "Sumqayıt", "Lənkəran"])).sum()), "city.value_counts()")
    add("Ardıcıllıq", "phone: kanonik olmayan format (+994XXXXXXXXX deyil)",
        int((~c["phone"].str.fullmatch(r"\+994\d{9}")).sum()), "regex ilə format yoxlaması")
    add("Vaxtında olma", "order_date > 2026-12-31 (2027 tarixi)", int((dt > pd.Timestamp("2026-12-31")).sum()),
        "pd.to_datetime(...) və max/min tarix; parse xətası = %d" % int(dt.isna().sum()))
    thr = res["cfg"].get("derived", {}).get("outlier_threshold")
    n_out = int((amt > thr).sum()) if thr else 0
    add("Dəqiqlik", f"orders.amount > {thr:,.0f} (≈×500 şübhəli məbləğ)" if thr else "outlier yoxlanmadı", n_out,
        "log-miqyasda Q3 + 3·IQR hədd (təmizlənmiş məbləğlər üzərində); describe(): mean ≫ median")
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sid", default=DEFAULT_CFG["sid"])
    ap.add_argument("--na-amount", choices=["drop", "median"], default=DEFAULT_CFG["na_amount"])
    ap.add_argument("--negatives", choices=["drop", "abs"], default=DEFAULT_CFG["negatives"])
    ap.add_argument("--outliers", choices=["iqr", "keep"], default=DEFAULT_CFG["outliers"])
    ap.add_argument("--outlier-k", type=float, default=DEFAULT_CFG["outlier_k"])
    ap.add_argument("--outlier-max", type=float, default=None, help="sabit yuxarı hədd (məs. 1000)")
    ap.add_argument("--orphans", choices=["quarantine", "keep"], default=DEFAULT_CFG["orphans"])
    ap.add_argument("--date-cutoff", default=DEFAULT_CFG["date_cutoff"])
    ap.add_argument("--out", default="outputs")
    a = ap.parse_args()
    cfg = dict(DEFAULT_CFG, sid=a.sid, na_amount=a.na_amount, negatives=a.negatives, outliers=a.outliers,
               outlier_k=a.outlier_k, outlier_max=a.outlier_max, orphans=a.orphans, date_cutoff=a.date_cutoff)
    os.makedirs(a.out, exist_ok=True)

    orders_raw, cust_raw = load_raw(cfg["sid"])

    # --- Dublikat müştəri xəbərdarlığı: təmizləmədən əvvəl merge nə edir? ---
    demo = {}
    try:
        orders_raw.drop_duplicates().merge(cust_raw, on="customer_id", how="left", validate="m:1")
        demo["merge_error"] = None
    except pd.errors.MergeError as e:
        demo["merge_error"] = str(e)
    naive = orders_raw.drop_duplicates().merge(cust_raw, on="customer_id", how="left")  # validate yoxdur!
    demo["naive_rows"] = len(naive)
    demo["orders_unique_rows"] = len(orders_raw.drop_duplicates())
    naive_amt = pd.to_numeric(naive["amount"], errors="coerce")
    demo["naive_amount_sum"] = float(naive_amt.sum())
    demo["true_amount_sum"] = float(pd.to_numeric(orders_raw.drop_duplicates()["amount"], errors="coerce").sum())

    res = clean_and_merge(cfg, orders_raw, cust_raw, keep_snapshots=True)
    final, log = res["final"], res["log"]

    # --- 2. cleaning_log.csv ---
    log_path = "cleaning_log.csv" if a.out == "outputs" else f"{a.out}/cleaning_log.csv"
    pd.DataFrame(log).to_csv(log_path, index=False, encoding="utf-8-sig")
    qd = quality_dimensions(orders_raw, cust_raw, res)
    qd.to_csv(f"{a.out}/quality_dimensions.csv", index=False, encoding="utf-8-sig")

    # --- 3. orphan-lar ---
    res["orphans"].drop(columns=["_merge", "city"], errors="ignore").to_csv(f"{a.out}/orphan_orders.csv", index=False)
    final.to_csv(f"{a.out}/orders_clean_merged.csv", index=False)  # .gitignore-dadır

    # --- 4. analitika ---
    pv = pivot_city_month(final)
    pv_out = pv.copy()
    pv_out["Cəmi"] = pv.sum(axis=1)
    pv_out.loc["Cəmi"] = pv_out.sum(axis=0)
    pv_out.to_csv(f"{a.out}/pivot_city_month.csv", encoding="utf-8-sig")
    med, n_cust2, mean_gap = median_gap_days(final)
    med_c, n_cust2c, _ = median_gap_days(final[final["status"] == "completed"])
    top = top_month_city(pv)

    # --- həssaslıq: outlier-lər saxlansaydı? ---
    sens = {}
    if "before_outliers" in res["snaps"]:
        b = res["snaps"]["before_outliers"].merge(res["cust"][["customer_id", "city"]], on="customer_id", how="inner")
        b["status"] = b["status"].str.strip().str.lower()
        pv2 = pivot_city_month(b)
        sens = top_month_city(pv2)
        sens["total_completed_revenue_with_outliers"] = float(pv2.values.sum())
        sens["total_completed_revenue_clean"] = float(pv.values.sum())
        thr = res["cfg"].get("derived", {}).get("outlier_threshold")
        if thr:
            cc = b[(b["status"] == "completed")]
            sens["outlier_rows_completed"] = int((cc["amount"] > thr).sum())
            sens["outlier_revenue_completed"] = float(cc.loc[cc["amount"] > thr, "amount"].sum())

    results = dict(
        cfg={k: v for k, v in res["cfg"].items()},
        orders_raw_rows=len(orders_raw), customers_raw_rows=len(cust_raw),
        orders_clean_rows=len(res["orders"]), customers_clean_rows=len(res["cust"]),
        final_rows=len(final), orphan_orders=len(res["orphans"]),
        orphan_customer_ids=int(res["orphans"]["customer_id"].nunique()),
        completed_rows=int((final["status"] == "completed").sum()),
        median_days_1st_2nd_all=med, customers_with_2plus_orders=n_cust2, mean_days_1st_2nd_all=mean_gap,
        median_days_1st_2nd_completed_only=med_c, customers_with_2plus_completed=n_cust2c,
        top=top, sensitivity_outliers_kept=sens, duplicate_customer_demo=demo,
        total_completed_revenue=float(pv.values.sum()),
    )
    with open(f"{a.out}/results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2, default=str)

    pd.set_option("display.width", 200, "display.max_columns", 30, "display.max_colwidth", 90)
    print("=== cleaning_log.csv ===")
    print(pd.DataFrame(log).drop(columns="səbəb").to_string(index=False))
    print("\n=== 6 keyfiyyət ölçüsü (xam data) ===")
    print(qd.drop(columns="necə_yoxlanıb").to_string(index=False))
    print("\n=== 4(a) pivot (şəhər × ay, completed) ===")
    print(pv_out.round(0).astype(int).to_string())
    print(f"\n4(b) 1-ci və 2-ci sifariş arası median gün: {med} (müştəri sayı: {n_cust2}); yalnız completed: {med_c}")
    print("4(c)", top)
    print("\n=== nəticə JSON ===")
    print(json.dumps(results, ensure_ascii=False, indent=2, default=str))


if __name__ == "__main__":
    main()
