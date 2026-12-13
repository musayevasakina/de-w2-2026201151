# DEFENSE.md — 5 dəqiqəlik şifahi müdafiə şpargalkası (ID 2026201151)

## 30 saniyəlik izah
Xam: orders 61 538, customers 2 167. Təmizləmə ardıcıllığı (hər addım `s0*.py` və `c0*.py` fayllarında ayrıca fayl):
dublikat −387 → boş məbləğ −201 → mənfi −348 → 2027 tarixi −115 → outlier −122 → (status/şəhər/telefon dəyişir, silinmir) → merge: müştərisi yox −812 → **59 553**.
Müştəri: 2 167 → 16 dublikat silindi → 2 151. Əvvəlcə müştəri cədvəli həll olunur, çünki `validate="m:1"` təkrar ID-də `MergeError` verir.

## Əzbər rəqəmlər
61 538 → 59 553 · customers 2 151 · outlier həddi 1 443,35 · orphan 812 (30 ID: 2152–2181)
`completed` 29 674 · gəlir 1 347 808 · ən yaxşı ay Mart (117 110) · şəhər Gəncə (346 383) · median 9 gün (completed: 17)
pandas 0,141 s · Polars 0,042 s (≈3,3×)

## "Qaydanı dəyişin" — yerində sətir sayı (təmiz sifariş / merge-dən sonra son)
Əmr: `python pipeline_pandas.py <bayraq> --out /tmp/x` → `/tmp/x/results.json` (`orders_clean_rows`, `final_rows`) və ya `/tmp/x/cleaning_log.csv`.

| Dəyişiklik | Bayraq | orders təmiz | son (merge-dən sonra) |
|---|---|---|---|
| Susmaya görə | — | 60 365 | **59 553** |
| Boş məbləği medianla doldur | `--na-amount median` | 60 566 | 59 753 |
| Mənfini `abs()` et | `--negatives abs` | 60 713 | 59 893 |
| Outlier-ləri saxla | `--outliers keep` | 60 487 | 59 674 |
| Outlier həddi 200 | `--outlier-max 200` | 59 624 | 58 822 |
| Orphan-ları "Naməlum" ilə saxla | `--orphans keep` | 60 365 | 60 365 |

Əl ilə hesab (kağızda): məs. `--na-amount median` → +201 (silinmirdi) → 60 365 + 201 = 60 566 ✓; orphan-ları saxla → 60 365 (812 geri qayıdır) ✓.
Kod yerində dəyişmək istəsələr: `sNN_*.py` — hər qayda 5–10 sətirdir.

## Ehtimal olunan suallar
- **Niyə boş məbləği sildin?** Məbləğ gəlirin özüdür; doldurmaq pul uydurmaq olardı (DECISIONS Q1). Silmək 0,33%.
- **Niyə log-IQR?** Məbləğ lognormaldır, xətti IQR sağ quyruğu səhv "outlier" sayardı. Hədd = exp(Q3_log + 3·IQR_log).
- **Outlier-ləri saxlasaydın?** Gəlirin 46,7%-i 53 sətirdən gələrdi, ən yaxşı ay Mart → Dekabr olardı.
- **`validate="m:1"` nə edir?** Sağ cədvəldə açar təkrarlanırsa xəta verir (dublikat müştəri sifarişləri ikiqat sayardı: +462 sətir, +21 928 gəlir).
- **`indicator=True`?** `_merge` sütunu: `both` / `left_only` (orphan) / `right_only`. 812 `left_only`.
- **Orphan-ları niyə silmədin?** Karantin: analitikaya girmir, amma mənbə problemi izlənir.
- **Polars niyə sürətlidir?** Lazy → optimizer: filtri scan-a itələyir, `phone/email` oxumur (`PROJECT 2/4 COLUMNS`), çox nüvəli icra, Rust. Data kiçik olduğu üçün mütləq fərq ~0,1 s.
- **Niyə pivot lazy deyil?** `pivot` yalnız eager DataFrame-də var; `group_by` lazydir, pivot `collect()`-dən sonradır.
- **Median/orta nə fərq edir (b)?** Median 9, orta 13,1 — paylanma sağa çəkilib; median dayanıqlıdır.
