# Hər təmizləmə addımı ayrıca fayldır: apply(df, cfg) -> (df, təsir_edən_sətir, səbəb)
import s01_orders_dedup, s02_orders_amount_na, s03_orders_negative
import s04_orders_date, s05_orders_outliers, s06_orders_status
import c01_customers_dedup, c02_customers_city, c03_customers_phone

ORDER_STEPS = [s01_orders_dedup, s02_orders_amount_na, s03_orders_negative,
               s04_orders_date, s05_orders_outliers, s06_orders_status]
CUSTOMER_STEPS = [c01_customers_dedup, c02_customers_city, c03_customers_phone]
