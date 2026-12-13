import unicodedata

NAME = "şəhər adlarının vahidləşdirilməsi"
DIM = "Ardıcıllıq"

CITY_MAP = {
    "bakı": "Bakı", "baki": "Bakı", "baku": "Bakı",
    "gəncə": "Gəncə", "gence": "Gəncə", "ganja": "Gəncə",
    "sumqayıt": "Sumqayıt", "sumgait": "Sumqayıt",
    "lənkəran": "Lənkəran", "lankaran": "Lənkəran",
}


def norm_key(s):
    return unicodedata.normalize("NFC", s).strip().lower()


def apply(df, cfg):
    df = df.copy()
    new = df["city"].map(lambda s: CITY_MAP[norm_key(s)])  # naməlum yazılış olsa KeyError verir
    n = int((new != df["city"]).sum())
    k_before, k_after = df["city"].nunique(), new.nunique()
    df["city"] = new
    return df, n, (f"[{DIM}] {k_before} fərqli yazılış -> {k_after} şəhər; {n} sətir dəyişdi "
                   "(boşluq, böyük/kiçik hərf, Gence/GANJA/BAKU/Sumgait/Lankaran)")
