import os
from pathlib import Path
from decimal import Decimal

import pandas as pd
import psycopg2
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

# Чтение исходных данных
df = pd.read_csv(
    BASE_DIR / "data" / "sales.csv",
    dtype=str
)

# Подключение к PostgreSQL
connection = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)

cursor = connection.cursor()

# Получение показателей из NDS
cursor.execute("""
    SELECT
        COUNT(*),
        COUNT(DISTINCT invoice_id),
        SUM(quantity),
        SUM(total),
        SUM(cogs),
        SUM(tax),
        SUM(gross_income)
    FROM nds.sales;
""")

actual = cursor.fetchone()

# Расчёт показателей исходного CSV
expected = (
    len(df),
    df["Invoice ID"].nunique(),
    df["Quantity"].astype(int).sum(),
    sum(df["Total"].map(Decimal)),
    sum(df["cogs"].map(Decimal)),
    sum(df["Tax 5%"].map(Decimal)),
    sum(df["gross income"].map(Decimal))
)

names = [
    "Количество продаж",
    "Уникальные чеки",
    "Количество товаров",
    "Общая сумма продаж",
    "Себестоимость",
    "Налог",
    "Валовой доход"
]

print("=== СВЕРКА CSV И NDS ===")

for name, source, target in zip(names, expected, actual):
    status = "OK" if source == target else "ERROR"

    print(f"\n{name}:")
    print(f"  CSV: {source}")
    print(f"  NDS: {target}")
    print(f"  Результат: {status}")

# Проверка состава идентификаторов
cursor.execute("SELECT invoice_id FROM nds.sales")

nds_ids = {row[0] for row in cursor.fetchall()}
csv_ids = set(df["Invoice ID"])

print("\n=== ПРОВЕРКА ЧЕКОВ ===")
print("Отсутствующие чеки:", len(csv_ids - nds_ids))
print("Лишние чеки:", len(nds_ids - csv_ids))

cursor.close()
connection.close()

if expected != actual or csv_ids != nds_ids:
    print("\nОбнаружены расхождения!")
    raise SystemExit(1)

print("\nВсе проверки NDS пройдены успешно!")