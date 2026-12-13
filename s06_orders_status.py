NAME = "status yazılışı"
DIM = "Ardıcıllıq"


def apply(df, cfg):
    new = df["status"].str.strip().str.lower()
    n = int((new != df["status"]).sum())
    df = df.copy()
    df["status"] = new
    return df, n, f"[{DIM}] 'Completed' -> 'completed': {n} sətirdə yazılış vahidləşdirildi (sətir silinmədi)"
