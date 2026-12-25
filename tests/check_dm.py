import os
from pathlib import Path

import psycopg2
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

# 1. Подключение к PostgreSQL

connection = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)

cursor = connection.cursor()

# 2. Получение контрольных показателей из DDS

cursor.execute("""
    SELECT
        COUNT(*),
        SUM(quantity),
        SUM(total),
        SUM(cogs),
        SUM(gross_income),
        SUM(tax)
    FROM dds.fact_sales;
""")

expected = cursor.fetchone()

# 3. Список аналитических витрин

views = [
    "sales_overview",
    "sales_by_branch",
    "sales_by_product",
    "sales_by_date",
    "sales_by_customer",
    "sales_by_payment"
]

all_ok = True

# 4. Проверка каждой витрины

print("=== ПРОВЕРКА СЛОЯ DM ===")

for view in views:

    cursor.execute(f"""
        SELECT
            SUM(sales_count),
            SUM(total_quantity),
            SUM(total_revenue),
            SUM(total_cogs),
            SUM(total_gross_income),
            SUM(total_tax)
        FROM dm.{view};
    """)

    actual = cursor.fetchone()

    if actual == expected:
        print(f"{view}: OK")
    else:
        print(f"{view}: ERROR")
        print("Ожидалось:", expected)
        print("Получено:", actual)
        all_ok = False

# 5. Проверка детальной витрины sales_detail

cursor.execute("""
    SELECT COUNT(DISTINCT invoice_id)
    FROM dds.fact_sales;
""")

expected_detail = expected + cursor.fetchone()

cursor.execute("""
    SELECT
        COUNT(*),
        SUM(quantity),
        SUM(total),
        SUM(cogs),
        SUM(gross_income),
        SUM(tax),
        COUNT(DISTINCT invoice_id)
    FROM dm.sales_detail;
""")

actual_detail = cursor.fetchone()

if actual_detail == expected_detail:
    print("sales_detail: OK")
else:
    print("sales_detail: ERROR")
    print("Ожидалось:", expected_detail)
    print("Получено:", actual_detail)
    all_ok = False

# 6. Итоговый результат

print("\n=== ИТОГ ПРОВЕРКИ ===")

if all_ok:
    print("Все витрины прошли проверку успешно!")
else:
    print("Обнаружены расхождения!")

cursor.close()
connection.close()

if not all_ok:
    raise SystemExit(1)