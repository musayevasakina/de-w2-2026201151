NAME = "təkrar customer_id"
DIM = "Unikallıq"


def apply(df, cfg):
    out = df.drop_duplicates(subset="customer_id", keep="first")
    # yoxlama: təkrarlar tam surətdir (fərqli məlumatlı iki 'eyni' müştəri yoxdur)
    assert len(df.drop_duplicates()) == len(out), "customer_id təkrarı tam surət deyil!"
    n = len(df) - len(out)
    return out, n, (f"[{DIM}] {n} təkrar müştəri sətri silindi; olmasaydı merge(validate='m:1') "
                    "xəta verərdi / sifarişlər ikiqat sayılardı")
