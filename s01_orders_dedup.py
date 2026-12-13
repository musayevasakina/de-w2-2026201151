NAME = "tam dublikat sətirləri sil"
DIM = "Unikallıq"


def apply(df, cfg):
    out = df.drop_duplicates(keep="first")
    # yoxlama: dublikatlar yalnız tam surətlərdir (order_id eyni, sətir eyni)
    assert out["order_id"].is_unique, "order_id təkrarı tam surət deyil!"
    n = len(df) - len(out)
    return out, n, f"[{DIM}] order_id və bütün sütunları eyni olan {n} surət sətri silindi; ilk sətir saxlanıldı"
