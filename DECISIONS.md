# DECISIONS.md — Qərar jurnalı (ID 2026201151)

Hər qərar: problem → seçilən yol → rədd edilən alternativ → səbəb → mənim datamda rəqəm təsiri.
Qaydanı dəyişmək üçün CLI bayraqları var (müdafiədə yerində sətir sayını göstərmək üçün): `python pipeline_pandas.py --help`.

## Q1. Boş (`N/A`) məbləğ — silmək, yoxsa doldurmaq?
- **Seçim:** silmək (201 sətir; xam datada 204, 3-ü dublikat idi).
- **Rədd edilən:** median ilə doldurmaq (`--na-amount median`).
- **Səbəb:** məbləğ gəlirin özüdür; doldurmaq pul məbləği uydurmaq deməkdir. Boş sətirlərin payı cəmi ~0,33%-dir, silmək nəticəni pozmur. Median ilə doldursaydım: 201 uydurma məbləğ (≈ 201 × 33 ≈ 6 600 cəmi) əlavə olunardı; yalnız `completed` gəlir 1 347 808 → 1 351 135 (+3 327) olardı, sətir sayı isə 59 553 → 59 753.
- **Zəif cəhət:** silinən sifariş (b) bəndində "sifarişin faktı"ndan çıxır; təsir kiçikdir.

## Q2. Mənfi məbləğ — silmək, yoxsa mütləq qiymətə çevirmək?
- **Seçim:** silmək (348 sətir; xam datada 350).
- **Rədd edilən:** `abs()` (`--negatives abs`).
- **Səbəb:** mənfi işarənin səbəbini bilmirik (geri qaytarma? daxiletmə səhvi?). Geri qaytarma olsa, `abs()` onu gəlir kimi yazar — yanlış istiqamətdə səhv. Silmək konservativdir.
- **Təsir:** `abs()` ilə 60 713 / 59 893 sətir qalardı (+348).

## Q3. Outlier-lər (×500 məbləğlər) — silmək, saxlamaq, yoxsa kəsmək (winsorize)?
- **Seçim:** silmək (122 sətir). Hədd data-driven: log-miqyasda `Q3 + 3·IQR` → **1 443,35**.
- **Rədd edilən:** (a) saxlamaq; (b) 99-cu faizlə kəsmək; (c) adi (xətti) IQR.
- **Səbəb:** məbləğ lognormal paylanıb (median 32,95; çoxu <100), ona görə xətti IQR yanlış hədd verərdi (sağ quyruq normaldır), log-miqyas düzgündür. Silinənlər medianın ~500 qatıdır — daxiletmə/vahid xətası kimi görünür, real sifariş yox. Kəsmək (winsorize) də saxta məbləğ yaradardı.
- **Sübut:** saxlasaydım, `completed` gəlirin **46,7%-i** (1 181 385 / 2 529 193) yalnız 53 sətirdən gələrdi və "ən çox gəlirli ay" Mart-dan (117 109,54) Dekabr-a (281 962,92) keçərdi — yəni nəticəni outlier-lər idarə edərdi.
- **Qeyd:** 1 000–1 443 aralığında heç bir sətir yoxdur, ona görə `--outlier-max 1000` eyni nəticə verir; `--outlier-max 200` verirsə 59 624 / 58 822 sətir qalır (həddi çox aşağı salsaq real sifarişləri də atırıq).

## Q4. Müştərisi tapılmayan sifarişlər (orphan) — silmək, "Naməlum" şəhərlə saxlamaq, yoxsa karantin?
- **Seçim:** karantin: analitikadan çıxarılır, `outputs/orphan_orders.csv`-ə yazılır (812 sifariş, `customer_id` 2152–2181, cəmi 30 fərqli ID).
- **Rədd edilən:** `city="Naməlum"` ilə saxlamaq (`--orphans keep`; 60 365 sətir qalardı və pivotda saxta "Naməlum" şəhəri yaranardı).
- **Səbəb:** şəhərə aid edilə bilmir, amma ID-lər mənbədə problem göstərir (müştəri cədvəlində olmayan 30 ID) — səssiz silmək əvəzinə ayrıca faylda saxlayıram ki, mənbə sistemə qaytarmaq olsun.

## Q5. Dublikatlar — `drop_duplicates()` təhlükəsizdirmi?
- **Seçim:** orders-də tam sətir dublikatı, customers-də `customer_id` üzrə; hər ikisində `assert` ilə yoxladım ki, təkrarlar *tam surətdir* (fərqli məlumatlı iki "eyni" sətir yoxdur).
- **Səbəb:** assert uğursuz olsaydı, hansının düzgün olduğunu bilmək üçün qayda lazım olardı (məs. ən son). Burada lazım deyil.
- **Rədd edilən:** yalnız `order_id` üzrə silmək — eyni nəticə verərdi, amma tam surət olduğunu sübut etməzdi.

## Q6. "Gələcək tarix" nəyə görə 2026-12-31?
- **Seçim:** `order_date > 2026-12-31` silinir (115 sətir; xam datada 116 = 15.03.2027).
- **Rədd edilən:** "bu günə (13.12.2026) görə gələcək" qaydası — onda 2026-nın qalan günləri də atılardı (2 934 sətir), halbuki data bütün 2026-nı əhatə edir (01.01–28.12).

## Q7. 4(b) üçün hansı sifarişlər sayılır?
- **Seçim:** bütün təmiz sifarişlər (status fərq etmədən): median **9 gün** (2 151 müştəri).
- **Alternativ:** yalnız `completed`: median **17 gün**. Tapşırıq (a)-da "yalnız tamamlanmış" deyir, (b)-də demir — ona görə (b)-də filtr qoymadım. Hər iki rəqəm hesabatdadır.

## Q8. Email boşluğu (75)
- **Seçim:** toxunmuram (NaN qalır). Analitikada istifadə olunmur, uydurma email mənasızdır.
