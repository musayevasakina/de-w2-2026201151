# REPORT — Həftə 2: Çirkli datanın təmizlənməsi

Ad, soyad: ____Sakina Musayeva__________________ · Tələbə ID: **2026201151** · Qrup: M656a
Data: `python gen_w2.py 2026201151` · pandas 3.0.5 · Polars 2.2.0

## 1. Sətir sayları

| Cədvəl | Başlanğıc | Son |
|---|---|---|
| orders | 61 538 | **59 553** (təmizləmə + merge sonrası) |
| customers | 2 167 | **2 151** |

61 538 → 59 553: cəmi **1 985** sətir atıldı (3,23%).

## 2. Atılan sətir qrupları və səbəbləri (ardıcıl, `cleaning_log.csv`)

| # | Qrup | Atılan | Qalan | Səbəb |
|---|---|---|---|---|
| 1 | Tam dublikat | 387 | 61 151 | order_id və bütün sütunlar eyni (surət); ilk sətir qalır |
| 2 | Boş məbləğ (`N/A`) | 201 | 60 950 | gəliri uydurmamaq üçün doldurmaq əvəzinə silindi |
| 3 | Mənfi məbləğ | 348 | 60 602 | sifariş məbləği mənfi ola bilməz; səbəbi (geri qaytarma/səhv) məlum deyil |
| 4 | Tarix 2027 | 115 | 60 487 | data 2026-nı əhatə edir; 15.03.2027 mümkün deyil |
| 5 | Outlier (> 1 443,35) | 122 | 60 365 | ≈×500 daxiletmə xətası, aşağıda bax |
| 6 | Orphan (müştəri yoxdur) | 812 | 59 553 | 30 ID (2152–2181) müştəri cədvəlində yoxdur; karantin faylına yazıldı |

Dəyişdirilib, amma silinməyib: status yazılışı (15 061 sətir), şəhər adları (1 297 müştəri sətri, 11 yazılış → 4 şəhər), telefon formatı (2 151 sətir, 3 format → `+994XXXXXXXXX`). Müştəri cədvəlində 16 dublikat silindi.

Qeyd: addım cədvəlindəki saylar ardıcıldır (məs. 204 N/A-nın 3-ü artıq dublikat kimi silinmişdi → 201). Aşağıdakı keyfiyyət cədvəli isə **xam** datada müstəqil hesablanıb.

## 3. Altı keyfiyyət ölçüsü (xam data)

| Ölçü | Tapılan problem | Say |
|---|---|---|
| Tamlıq | `amount` boş / `N/A` | 204 |
| Tamlıq | `email` boş (silinmədi) | 75 |
| Unikallıq | orders tam dublikat | 387 |
| Unikallıq | customers təkrar `customer_id` | 16 |
| Düzgünlük | `amount < 0` | 350 |
| Düzgünlük | sifarişin `customer_id`-si müştəri cədvəlində yoxdur (təkrarsız) | 824 → təmizləmədən sonra 812 |
| Ardıcıllıq | `status` `Completed` / `completed` | 15 353 |
| Ardıcıllıq | şəhərin 11 yazılışı (kanonik olmayan sətir) | 1 307 |
| Ardıcıllıq | telefonun 3 formatı | 2 167 (hamısı kanonik formada deyil) |
| Vaxtında olma | `order_date` 2027-ci ildə | 116 |
| Dəqiqlik | `amount` > 1 443 (≈×500) | 124 (dublikatlarla) → 122 |

Hər ölçü datada tapıldı; "tapılmadı" halı yoxdur. Əlavə yoxlama: tarixlərin hamısı parse oldu (0 xəta), şəhərdə NFC fərqi 0 sətir.

## 4. Birləşdirmə
- Əvvəlcə müştəri cədvəli həll edildi: xam cədvəllə `merge(validate="m:1")` **`MergeError`** verir (16 təkrar ID).
- `validate="m:1"` + `indicator=True` ilə birləşdirmədə **812** sifarişin (60 365-in 1,34%-i) müştərisi tapılmadı (`left_only`). Onları silmədim — `outputs/orphan_orders.csv`-ə karantinə qoydum, analitikadan çıxardım (şəhərə aid edilə bilmir; səbəb `DECISIONS.md` Q4).

## 5. Analitik nəticələr (təmiz data, yalnız `completed` = 29 674 sifariş)

**(a) Şəhər × ay gəliri** (tam cədvəl: `outputs/pivot_city_month.csv`)

| Şəhər | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | Cəmi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Bakı | 26 130 | 28 298 | 30 049 | 30 428 | 27 723 | 28 101 | 27 566 | 26 177 | 26 504 | 28 882 | 25 360 | 26 848 | 332 069 |
| Gəncə | 31 121 | 30 337 | 28 421 | 28 990 | 27 769 | 27 411 | 28 939 | 27 712 | 27 707 | 28 798 | 30 590 | 28 588 | 346 383 |
| Lənkəran | 27 975 | 27 354 | 28 976 | 25 881 | 29 224 | 25 511 | 28 205 | 26 803 | 27 054 | 30 575 | 30 468 | 25 304 | 333 330 |
| Sumqayıt | 27 368 | 28 381 | 29 664 | 26 193 | 29 051 | 32 683 | 27 942 | 29 465 | 28 368 | 24 262 | 25 958 | 26 694 | 336 027 |
| **Cəmi** | 112 594 | 114 370 | 117 110 | 111 492 | 113 768 | 113 706 | 112 653 | 110 157 | 109 633 | 112 518 | 112 376 | 107 433 | **1 347 808** |

**(b)** 1-ci və 2-ci sifariş arası günlərin **medianı = 9 gün** (2 151 müştəri; orta 13,1). Yalnız `completed` sifarişlərlə 17 gün.

**(c)** Ən çox gəlirli **ay: Mart (117 109,54)**; ən çox gəlirli **şəhər: Gəncə (346 382,59)**; ən güclü tək (şəhər, ay) xanası: **Sumqayıt, İyun (32 682,52)**.

## 6. Outlier-ləri niyə sildim
- Məbləğ lognormaldır: median 32,95, amma xam orta 91,18 və maksimum 110 550. Hədd log-miqyasda `Q3 + 3·IQR` = 1 443,35. 122 sətir silindi.
- Silinənlər medianın ~500 qatıdır (daxiletmə/vahid xətası), real sifariş kimi görünmür.
- **Həssaslıq:** outlier-lər qalsaydı `completed` gəlirin 46,7%-i (1 181 385 / 2 529 193) cəmi 53 sətirdən gələrdi; ən gəlirli ay Mart-dan **Dekabr**-a (281 963), ən güclü xana Sumqayıt-İyun-dan Sumqayıt-Dekabr-a (137 244) keçərdi. Şəhər (Gəncə) dəyişməzdi. Yəni (c) cavabını outlier-lər müəyyən edərdi — buna görə sildim və bunu açıq yazıram.

## 7. pandas və Polars
- Polars lazy: `scan_csv/scan_ndjson` → təmizləmə → `join(validate="m:1")` → `group_by` → `collect()` → `pivot` (pivot yalnız eager DataFrame-dədir).
- **Nəticələr eynidir:** son sətir sayı 59 553 = 59 553; pivotda maksimum fərq 1,8·10⁻¹¹.
- **İcra müddəti** (oxu + təmizlə + merge + 4(a); 1 isinmə + 3 ölçmə, median):

| | 1 | 2 | 3 | Median |
|---|---|---|---|---|
| pandas | 0,131 s | 0,151 s | 0,141 s | **0,141 s** |
| Polars | 0,049 s | 0,037 s | 0,042 s | **0,042 s** |

  Polars ≈ **3,3× sürətli**. Data kiçikdir (61 min sətir), mütləq fərq ~0,1 s; böyük datada fərq artır.
- **`explain(optimized=True)`** (tam mətn: `outputs/polars_explain.txt`): optimizer (1) `amount IS NOT NULL AND amount >= 0` filtrini birbaşa CSV oxuma səviyyəsinə (`SELECTION`) itələyib; (2) müştəri cədvəlində `PROJECT 2/4 COLUMNS` — `phone` və `email` heç oxunmur, çünki pivotda lazım deyil; yəni telefon təmizləməsi lazy planda ümumiyyətlə icra olunmur, pandas isə onu icra edir (müqayisə tam "bərabər iş" deyil).

## 8. "Maraqlı məsləhətlər" (sınanılanlar)
1. `df.sample(15, random_state=1)` — `head()` yox, təsadüfi sətirlər `Gence`, `Lankaran`, `(055)` kimi fərqli yazılışları dərhal göstərdi.
2. `describe(include="all")` — mean 91,18 ≫ median 32,95 və max 110 550 outlier-in ilk siqnalı oldu.
3. `unicodedata.normalize("NFC")` — 0 sətir fərqlənir, yəni şəhər fərqləri Unicode deyil, real yazılış fərqidir.
4. `lf.explain(optimized=True)` — filtrin scan-a itildiyini və istifadə olunmayan sütunların oxunmadığını göstərdi.

## 9. Müştəri cədvəlində dublikat sətir gəlir hesabatını necə dəyişir?
Dublikat qalsa və `validate` yazılmasa, `merge` həmin müştərinin hər sifarişini iki dəfə çıxarır: unikal 61 151 sifariş əvəzinə **61 613** sətir (+462), məbləğ cəmi 5 559 114,66 əvəzinə **5 581 042,95** (+21 928,29). `validate="m:1"` isə bunu `MergeError` ilə dayandırır.
