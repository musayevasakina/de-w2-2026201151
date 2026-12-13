import pandas as pd

NAME = "gələcək/dövrdən kənar tarix"
DIM = "Vaxtında olma"


def apply(df, cfg):
    df = df.copy()
    df["order_dt"] = pd.to_datetime(df["order_date"], format="%d.%m.%Y")  # xəta olsa dayanır
    mask = df["order_dt"] > pd.Timestamp(cfg["date_cutoff"])
    n = int(mask.sum())
    out = df[~mask]
    return out, n, (f"[{DIM}] order_date > {cfg['date_cutoff']} olan {n} sətir silindi "
                    "(data 2026-cı ili əhatə edir, 2027 tarixli sifariş mümkün deyil)")
