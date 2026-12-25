import os
from pathlib import Path

import psycopg2
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

connection = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)

cursor = connection.cursor()

# 1. Сравнение основных показателей NDS и DDS

cursor.execute("""
    SELECT
        COUNT(*),
        SUM(quantity),
        SUM(total),
        SUM(cogs),
        SUM(tax),
        SUM(gross_income)
    FROM nds.sales;
""")

nds = cursor.fetchone()

cursor.execute("""
    SELECT
        COUNT(*),
        SUM(quantity),
        SUM(total),
        SUM(cogs),
        SUM(tax),
        SUM(gross_income)
    FROM dds.fact_sales;
""")

dds = cursor.fetchone()

metrics = [
    "Количество продаж",
    "Количество товаров",
    "Общая сумма продаж",
    "Себестоимость",
    "Налог",
    "Валовой доход"
]

print("=== СРАВНЕНИЕ NDS И DDS ===")

all_ok = True

for name, nds_value, dds_value in zip(metrics, nds, dds):
    result = nds_value == dds_value

    print(f"\n{name}:")
    print("NDS:", nds_value)
    print("DDS:", dds_value)
    print("Результат:", "OK" if result else "ERROR")

    if not result:
        all_ok = False

# 2. Проверка отсутствующих чеков

cursor.execute("""
    SELECT COUNT(*)
    FROM nds.sales AS n
    LEFT JOIN dds.fact_sales AS d
        ON n.invoice_id = d.invoice_id
    WHERE d.invoice_id IS NULL;
""")

missing = cursor.fetchone()[0]

# 3. Проверка лишних чеков

cursor.execute("""
    SELECT COUNT(*)
    FROM dds.fact_sales AS d
    LEFT JOIN nds.sales AS n
        ON d.invoice_id = n.invoice_id
    WHERE n.invoice_id IS NULL;
""")

extra = cursor.fetchone()[0]

print("\n=== ПРОВЕРКА ЧЕКОВ ===")
print("Отсутствующие чеки:", missing)
print("Лишние чеки:", extra)

# 4. Проверка календаря

cursor.execute("""
    SELECT MIN(full_date), MAX(full_date), COUNT(*)
    FROM dds.dim_date;
""")

date_min, date_max, days = cursor.fetchone()

cursor.execute("""
    SELECT MIN(sale_date), MAX(sale_date)
    FROM nds.sales;
""")

nds_min, nds_max = cursor.fetchone()

calendar_ok = (
    date_min == nds_min
    and date_max == nds_max
    and days == (nds_max - nds_min).days + 1
)

print("\n=== ПРОВЕРКА КАЛЕНДАРЯ ===")
print("Начало периода:", date_min)
print("Конец периода:", date_max)
print("Количество дней:", days)
print("Результат:", "OK" if calendar_ok else "ERROR")

# 5. Итоговый результат

print("\n=== ИТОГ ПРОВЕРКИ ===")

success = all_ok and missing == 0 and extra == 0 and calendar_ok

if success:
    print("Все проверки пройдены успешно!")
else:
    print("Обнаружены расхождения!")

cursor.close()
connection.close()

if not success:
    raise SystemExit(1)