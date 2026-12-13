NAME = "mənfi məbləğ"
DIM = "Düzgünlük"


def apply(df, cfg):
    mask = df["amount"] < 0
    n = int(mask.sum())
    if cfg["negatives"] == "abs":
        df = df.copy()
        df.loc[mask, "amount"] = df.loc[mask, "amount"].abs()
        return df, n, f"[{DIM}] {n} mənfi məbləğ mütləq qiymətə çevrildi"
    out = df[~mask]
    return out, n, (f"[{DIM}] amount < 0 olan {n} sətir silindi: sifariş məbləği mənfi ola bilməz, "
                    "geri qaytarma/səhv olduğunu bilmirik")
