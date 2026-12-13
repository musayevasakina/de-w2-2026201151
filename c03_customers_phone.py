import re

NAME = "telefon formatı"
DIM = "Ardıcıllıq"


def norm_phone(s):
    d = re.sub(r"\D", "", s)
    d = d[3:] if d.startswith("994") else d[1:] if d.startswith("0") else d
    assert len(d) == 9, f"gözlənilməz telefon: {s}"
    return "+994" + d


def apply(df, cfg):
    df = df.copy()
    new = df["phone"].map(norm_phone)
    n = int((new != df["phone"]).sum())
    df["phone"] = new
    return df, n, (f"[{DIM}] 3 format ('+994 50 ...', '050-...', '(055) ...') -> '+994XXXXXXXXX'; "
                   f"{n} sətir dəyişdi")
