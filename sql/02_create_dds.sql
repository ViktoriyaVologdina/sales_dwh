CREATE SCHEMA IF NOT EXISTS dds;

-- Измерение: календарь
CREATE TABLE dds.dim_date (
    date_id INTEGER PRIMARY KEY,
    full_date DATE NOT NULL UNIQUE,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    month INTEGER NOT NULL,
    day INTEGER NOT NULL,
    day_of_week INTEGER NOT NULL
);

-- Измерение: филиалы
CREATE TABLE dds.dim_branch (
    branch_id INTEGER PRIMARY KEY,
    branch_code VARCHAR(10) NOT NULL UNIQUE,
    city VARCHAR(100) NOT NULL
);

-- Измерение: категории товаров
CREATE TABLE dds.dim_product_line (
    product_line_id INTEGER PRIMARY KEY,
    product_line_name VARCHAR(100) NOT NULL UNIQUE
);

-- Измерение: типы покупателей
CREATE TABLE dds.dim_customer_type (
    customer_type_id INTEGER PRIMARY KEY,
    customer_type_name VARCHAR(50) NOT NULL UNIQUE
);

-- Измерение: пол покупателей
CREATE TABLE dds.dim_gender (
    gender_id INTEGER PRIMARY KEY,
    gender_name VARCHAR(20) NOT NULL UNIQUE
);

-- Измерение: способы оплаты
CREATE TABLE dds.dim_payment (
    payment_method_id INTEGER PRIMARY KEY,
    payment_method_name VARCHAR(50) NOT NULL UNIQUE
);

-- Таблица фактов: продажи
CREATE TABLE dds.fact_sales (
    invoice_id VARCHAR(20) PRIMARY KEY,

    date_id INTEGER NOT NULL
        REFERENCES dds.dim_date(date_id),

    branch_id INTEGER NOT NULL
        REFERENCES dds.dim_branch(branch_id),

    product_line_id INTEGER NOT NULL
        REFERENCES dds.dim_product_line(product_line_id),

    customer_type_id INTEGER NOT NULL
        REFERENCES dds.dim_customer_type(customer_type_id),

    gender_id INTEGER NOT NULL
        REFERENCES dds.dim_gender(gender_id),

    payment_method_id INTEGER NOT NULL
        REFERENCES dds.dim_payment(payment_method_id),

    sale_time TIME NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    quantity INTEGER NOT NULL,
    tax DECIMAL(12,4) NOT NULL,
    total DECIMAL(12,4) NOT NULL,
    cogs DECIMAL(12,2) NOT NULL,
    gross_margin_percentage DECIMAL(12,9) NOT NULL,
    gross_income DECIMAL(12,4) NOT NULL,
    rating DECIMAL(3,1) NOT NULL
);