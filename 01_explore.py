# 01_explore.py — Tapşırıq 1: Tanıma
import sys
import pandas as pd

SID = sys.argv[1] if len(sys.argv) > 1 else "2026201151"
orders = pd.read_csv(f"orders_{SID}.csv")
cust = pd.read_json(f"customers_{SID}.jsonl", lines=True)

for name, df in [("ORDERS", orders), ("CUSTOMERS", cust)]:
    print(f"\n===== {name} =====")
    print("shape:", df.shape)
    df.info()
    print("\nisna().sum():\n", df.isna().sum())

print("\n--- orders.status value_counts ---")
print(orders["status"].value_counts(dropna=False))
print("\n--- orders.amount dtype / describe ---")
print(orders["amount"].dtype)
print(pd.to_numeric(orders["amount"], errors="coerce").describe())
print("\n--- customers.city value_counts ---")
print(cust["city"].value_counts(dropna=False))
print("\n--- customers.phone prefix value_counts ---")
print(cust["phone"].str.extract(r"^(\D+)")[0].value_counts())

print("\n--- sample(15, random_state=1) orders ---")
print(orders.sample(15, random_state=1))
print("\n--- sample(10, random_state=1) customers ---")
print(cust.sample(10, random_state=1))

print("\n--- Şübhəli məqamlar üçün rəqəmlər ---")
amt = pd.to_numeric(orders["amount"], errors="coerce")
print("amount mətn ('N/A'):", int(amt.isna().sum()))
print("amount < 0:", int((amt < 0).sum()))
print("amount > 5000:", int((amt > 5000).sum()), "| median:", amt.median())
print("orders tam dublikat:", int(orders.duplicated().sum()))
print("customers tam dublikat:", int(cust.duplicated().sum()))
print("customers customer_id dublikat:", int(cust["customer_id"].duplicated().sum()))
d = pd.to_datetime(orders["order_date"], format="%d.%m.%Y", errors="coerce")
print("order_date parse alınmayan:", int(d.isna().sum()))
print("order_date aralığı:", d.min().date(), "->", d.max().date())
print("order_date 2027-ci il (data 2026-nı əhatə edir):", int((d.dt.year == 2027).sum()))

# --- Maraqlı məsləhətlər: describe(include="all") və unicodedata NFC yoxlaması ---
import unicodedata
print("\n--- describe(include='all') orders ---")
print(orders.describe(include="all").to_string())
nfc_bad = int((cust["city"].map(lambda s: unicodedata.normalize("NFC", s) != s)).sum())
print("\ncity sütununda NFC-yə uyğun olmayan sətir:", nfc_bad)
print("city fərqli yazılış sayı (strip-siz):", cust["city"].nunique(),
      "| strip+lower sonra:", cust["city"].str.strip().str.lower().nunique())
