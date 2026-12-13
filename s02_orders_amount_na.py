import pandas as pd

NAME = "boş (N/A) məbləğ"
DIM = "Tamlıq"


def apply(df, cfg):
    df = df.copy()
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")  # 'N/A' -> NaN
    n = int(df["amount"].isna().sum())
    if cfg["na_amount"] == "median":
        df["amount"] = df["amount"].fillna(df["amount"].median())
        return df, n, f"[{DIM}] {n} boş məbləğ median ilə dolduruldu (sətir silinmədi)"
    out = df[df["amount"].notna()]
    return out, n, (f"[{DIM}] məbləği 'N/A' olan {n} sətir silindi: gəliri uydurmamaq üçün "
                    "doldurmaq əvəzinə atıldı")
