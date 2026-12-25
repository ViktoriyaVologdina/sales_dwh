import os
from pathlib import Path

import pandas as pd
import psycopg2
from dotenv import load_dotenv

# Определяем путь к проекту
BASE_DIR = Path(__file__).resolve().parents[1]

# Загружаем настройки подключения
load_dotenv(BASE_DIR / ".env")

# 1. Извлечение данных (Extract)
df = pd.read_csv(BASE_DIR / "data" / "sales.csv")

print("Загружено записей:", len(df))

# 2. Преобразование данных (Transform)
df["Date"] = pd.to_datetime(
    df["Date"], format="%m/%d/%Y"
).dt.date

df["Time"] = pd.to_datetime(
    df["Time"], format="%H:%M"
).dt.time

print("Дата и время преобразованы")

print(df[["Invoice ID", "Date", "Time"]].head())

# 3. Формирование справочников

branches = df[["Branch", "City"]].drop_duplicates()

product_lines = df[["Product line"]].drop_duplicates()

customer_types = df[["Customer type"]].drop_duplicates()

genders = df[["Gender"]].drop_duplicates()

payment_methods = df[["Payment"]].drop_duplicates()

print("\n=== СПРАВОЧНИКИ ===")
print("Филиалы:", len(branches))
print("Категории товаров:", len(product_lines))
print("Типы покупателей:", len(customer_types))
print("Пол покупателей:", len(genders))
print("Способы оплаты:", len(payment_methods))

# 4. Подключение к PostgreSQL

connection = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)

cursor = connection.cursor()

# 5. Загрузка справочников

cursor.executemany("""
    INSERT INTO nds.branches (branch_code, city)
    VALUES (%s, %s)
    ON CONFLICT (branch_code) DO NOTHING;
""", list(branches.itertuples(index=False, name=None)))

cursor.executemany("""
    INSERT INTO nds.product_lines (product_line_name)
    VALUES (%s)
    ON CONFLICT (product_line_name) DO NOTHING;
""", list(product_lines.itertuples(index=False, name=None)))

cursor.executemany("""
    INSERT INTO nds.customer_types (customer_type_name)
    VALUES (%s)
    ON CONFLICT (customer_type_name) DO NOTHING;
""", list(customer_types.itertuples(index=False, name=None)))

cursor.executemany("""
    INSERT INTO nds.genders (gender_name)
    VALUES (%s)
    ON CONFLICT (gender_name) DO NOTHING;
""", list(genders.itertuples(index=False, name=None)))

cursor.executemany("""
    INSERT INTO nds.payment_methods (payment_method_name)
    VALUES (%s)
    ON CONFLICT (payment_method_name) DO NOTHING;
""", list(payment_methods.itertuples(index=False, name=None)))

connection.commit()

print("\nСправочники успешно загружены!")

# 6. Получение идентификаторов справочников

cursor.execute("SELECT branch_code, branch_id FROM nds.branches")
branch_map = dict(cursor.fetchall())

cursor.execute("""
    SELECT product_line_name, product_line_id
    FROM nds.product_lines
""")
product_line_map = dict(cursor.fetchall())

cursor.execute("""
    SELECT customer_type_name, customer_type_id
    FROM nds.customer_types
""")
customer_type_map = dict(cursor.fetchall())

cursor.execute("SELECT gender_name, gender_id FROM nds.genders")
gender_map = dict(cursor.fetchall())

cursor.execute("""
    SELECT payment_method_name, payment_method_id
    FROM nds.payment_methods
""")
payment_method_map = dict(cursor.fetchall())

print("\n=== ИДЕНТИФИКАТОРЫ СПРАВОЧНИКОВ ===")
print(branch_map)
print(product_line_map)
print(customer_type_map)
print(gender_map)
print(payment_method_map)

# 7. Замена текстовых значений идентификаторами

df["branch_id"] = df["Branch"].map(branch_map)

df["product_line_id"] = df["Product line"].map(product_line_map)

df["customer_type_id"] = df["Customer type"].map(customer_type_map)

df["gender_id"] = df["Gender"].map(gender_map)

df["payment_method_id"] = df["Payment"].map(payment_method_map)

# Проверка преобразования

id_columns = [
    "branch_id",
    "product_line_id",
    "customer_type_id",
    "gender_id",
    "payment_method_id"
]

print("\n=== ПРЕОБРАЗОВАННЫЕ ДАННЫЕ ===")
print(df[["Invoice ID"] + id_columns].head())

print("\n=== ПРОВЕРКА ИДЕНТИФИКАТОРОВ ===")
print(df[id_columns].isna().sum())

if df[id_columns].isna().any().any():
    raise ValueError("Не удалось сопоставить идентификаторы")

# 8. Подготовка данных для загрузки продаж

sales_columns = [
    "Invoice ID",
    "branch_id",
    "product_line_id",
    "customer_type_id",
    "gender_id",
    "payment_method_id",
    "Date",
    "Time",
    "Unit price",
    "Quantity",
    "Tax 5%",
    "Total",
    "cogs",
    "gross margin percentage",
    "gross income",
    "Rating"
]

sales = df[sales_columns]

# 9. Загрузка продаж в NDS

cursor.executemany("""
    INSERT INTO nds.sales (
        invoice_id,
        branch_id,
        product_line_id,
        customer_type_id,
        gender_id,
        payment_method_id,
        sale_date,
        sale_time,
        unit_price,
        quantity,
        tax,
        total,
        cogs,
        gross_margin_percentage,
        gross_income,
        rating
    )
    VALUES (
        %s, %s, %s, %s,
        %s, %s, %s, %s,
        %s, %s, %s, %s,
        %s, %s, %s, %s
    )
    ON CONFLICT (invoice_id) DO NOTHING;
""", list(sales.itertuples(index=False, name=None)))

inserted_count = cursor.rowcount

connection.commit()

print("\n=== ЗАГРУЗКА ПРОДАЖ ===")
print("Записей в источнике:", len(sales))
print("Добавлено записей:", inserted_count)

cursor.execute("SELECT COUNT(*) FROM nds.sales")
print("Всего продаж в NDS:", cursor.fetchone()[0])

cursor.close()
connection.close()