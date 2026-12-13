import numpy as np

NAME = "kənar qiymətlər (outlier)"
DIM = "Dəqiqlik"


def threshold(amount, k):
    """Log-miqyasda Q3 + k*IQR (məbləğ lognormal paylanıb, adi IQR yanlış işləyərdi)."""
    la = np.log(amount[amount > 0])
    q1, q3 = la.quantile(0.25), la.quantile(0.75)  # linear interpolasiya
    return float(np.exp(q3 + k * (q3 - q1)))


def apply(df, cfg):
    if cfg["outliers"] == "keep":
        return df, 0, f"[{DIM}] outlier-lər silinmədi (saxlama rejimi)"
    thr = cfg["outlier_max"] if cfg["outlier_max"] else threshold(df["amount"], cfg["outlier_k"])
    cfg.setdefault("derived", {})["outlier_threshold"] = thr
    mask = df["amount"] > thr
    n = int(mask.sum())
    out = df[~mask]
    return out, n, (f"[{DIM}] amount > {thr:,.2f} olan {n} sətir silindi (hədd = exp(Q3_log + "
                    f"{cfg['outlier_k']}*IQR_log)); median-dan ~500 dəfə böyük, daxiletmə xətası xarakterlidir")
