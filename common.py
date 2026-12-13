# common.py — ümumi konfiqurasiya və xam datanın yüklənməsi
import pandas as pd

DEFAULT_CFG = dict(
    sid="2026201151",
    date_cutoff="2026-12-31",  # data dövrü = 2026-cı il; 2027 tarixli sifariş mümkün deyil
    na_amount="drop",          # drop | median   (boş məbləğ)
    negatives="drop",          # drop | abs      (mənfi məbləğ)
    outliers="iqr",            # iqr | keep      (kənar qiymətlər)
    outlier_k=3.0,             # log-miqyasda Q3 + k*IQR
    outlier_max=None,          # ədəd verilsə, IQR əvəzinə sabit yuxarı hədd
    orphans="quarantine",      # quarantine | keep  (müştərisi tapılmayan sifarişlər)
)


def load_raw(sid):
    orders = pd.read_csv(f"orders_{sid}.csv")
    cust = pd.read_json(f"customers_{sid}.jsonl", lines=True)
    return orders, cust
