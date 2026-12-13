# de-w2-2026201151 — Həftə 2: çirkli datanın təmizlənməsi

```bash
pip install pandas polars
python gen_w2.py 2026201151        # fərdi data
python 01_explore.py 2026201151    # Tapşırıq 1
python pipeline_pandas.py          # Tapşırıq 2-4  -> cleaning_log.csv, outputs/
python pipeline_polars.py          # Tapşırıq 5    -> nəticə yoxlaması, benchmark, explain
```
Hesabat: `REPORT.md` · Qərarlar: `DECISIONS.md` · AI: `AI_USAGE.md` · Müdafiə şpargalkası: `DEFENSE.md`
Struktur: `s0*/c0*.py` fayllarında — hər təmizləmə qaydası ayrıca fayl (`apply(df, cfg) -> (df, təsir_edən_sətir, səbəb)`).
