import os
from pathlib import Path

import psycopg2
from dotenv import load_dotenv

# Определяем путь к проекту
BASE_DIR = Path(__file__).resolve().parents[1]

# Загружаем настройки подключения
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

print("Подключение к PostgreSQL успешно!")

# 2. Загрузка измерений из NDS в DDS

cursor.execute("""
    INSERT INTO dds.dim_branch (branch_id, branch_code, city)
    SELECT branch_id, branch_code, city
    FROM nds.branches
    ON CONFLICT (branch_id) DO NOTHING;
""")

cursor.execute("""
    INSERT INTO dds.dim_product_line
        (product_line_id, product_line_name)
    SELECT product_line_id, product_line_name
    FROM nds.product_lines
    ON CONFLICT (product_line_id) DO NOTHING;
""")

cursor.execute("""
    INSERT INTO dds.dim_customer_type
        (customer_type_id, customer_type_name)
    SELECT customer_type_id, customer_type_name
    FROM nds.customer_types
    ON CONFLICT (customer_type_id) DO NOTHING;
""")

cursor.execute("""
    INSERT INTO dds.dim_gender (gender_id, gender_name)
    SELECT gender_id, gender_name
    FROM nds.genders
    ON CONFLICT (gender_id) DO NOTHING;
""")

cursor.execute("""
    INSERT INTO dds.dim_payment
        (payment_method_id, payment_method_name)
    SELECT payment_method_id, payment_method_name
    FROM nds.payment_methods
    ON CONFLICT (payment_method_id) DO NOTHING;
""")

connection.commit()

print("Измерения DDS успешно загружены!")

# 3. Формирование календаря

cursor.execute("""
    INSERT INTO dds.dim_date (
        date_id,
        full_date,
        year,
        quarter,
        month,
        day,
        day_of_week
    )
    SELECT
        TO_CHAR(d, 'YYYYMMDD')::INTEGER,
        d::DATE,
        EXTRACT(YEAR FROM d)::INTEGER,
        EXTRACT(QUARTER FROM d)::INTEGER,
        EXTRACT(MONTH FROM d)::INTEGER,
        EXTRACT(DAY FROM d)::INTEGER,
        EXTRACT(ISODOW FROM d)::INTEGER
    FROM generate_series(
        (SELECT MIN(sale_date) FROM nds.sales)::TIMESTAMP,
        (SELECT MAX(sale_date) FROM nds.sales)::TIMESTAMP,
        INTERVAL '1 day'
    ) AS calendar(d)
    ON CONFLICT (date_id) DO NOTHING;
""")

connection.commit()

cursor.execute("SELECT COUNT(*) FROM dds.dim_date")

print("Календарь успешно загружен!")
print("Количество дней:", cursor.fetchone()[0])

# 4. Загрузка таблицы фактов

cursor.execute("""
    INSERT INTO dds.fact_sales (
        invoice_id,
        date_id,
        branch_id,
        product_line_id,
        customer_type_id,
        gender_id,
        payment_method_id,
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
    SELECT
        s.invoice_id,
        d.date_id,
        s.branch_id,
        s.product_line_id,
        s.customer_type_id,
        s.gender_id,
        s.payment_method_id,
        s.sale_time,
        s.unit_price,
        s.quantity,
        s.tax,
        s.total,
        s.cogs,
        s.gross_margin_percentage,
        s.gross_income,
        s.rating
    FROM nds.sales AS s
    JOIN dds.dim_date AS d
        ON s.sale_date = d.full_date
    ON CONFLICT (invoice_id) DO NOTHING;
""")

inserted_count = cursor.rowcount

connection.commit()

cursor.execute("SELECT COUNT(*) FROM dds.fact_sales")

print("\n=== ЗАГРУЗКА DDS ===")
print("Добавлено продаж:", inserted_count)
print("Всего продаж в DDS:", cursor.fetchone()[0])

cursor.close()
connection.close()