CREATE SCHEMA IF NOT EXISTS nds;

-- 1. Справочник филиалов и городов
CREATE TABLE nds.branches (
    branch_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    branch_code VARCHAR(10) NOT NULL UNIQUE,
    city VARCHAR(100) NOT NULL
);

-- 2. Справочник категорий товаров
CREATE TABLE nds.product_lines (
    product_line_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    product_line_name VARCHAR(100) NOT NULL UNIQUE
);

-- 3. Справочник типов покупателей
CREATE TABLE nds.customer_types (
    customer_type_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_type_name VARCHAR(50) NOT NULL UNIQUE
);

-- 4. Справочник пола покупателей
CREATE TABLE nds.genders (
    gender_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    gender_name VARCHAR(20) NOT NULL UNIQUE
);

-- 5. Справочник способов оплаты
CREATE TABLE nds.payment_methods (
    payment_method_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    payment_method_name VARCHAR(50) NOT NULL UNIQUE
);

-- 6. Основная таблица продаж
CREATE TABLE nds.sales (
    -- Уникальный номер чека
    invoice_id VARCHAR(20) PRIMARY KEY,

    -- Внешние ключи для связи со справочниками
    branch_id INTEGER NOT NULL REFERENCES nds.branches(branch_id),
    product_line_id INTEGER NOT NULL REFERENCES nds.product_lines(product_line_id),
    customer_type_id INTEGER NOT NULL REFERENCES nds.customer_types(customer_type_id),
    gender_id INTEGER NOT NULL REFERENCES nds.genders(gender_id),
    payment_method_id INTEGER NOT NULL REFERENCES nds.payment_methods(payment_method_id),

    -- Дата и время продажи
    sale_date DATE NOT NULL,
    sale_time TIME NOT NULL,

    -- Количественные и финансовые показатели
    unit_price DECIMAL(10,2) NOT NULL,
    quantity INTEGER NOT NULL,
    tax DECIMAL(12,4) NOT NULL,
    total DECIMAL(12,4) NOT NULL,
    cogs DECIMAL(12,2) NOT NULL,
    gross_margin_percentage DECIMAL(12,9) NOT NULL,
    gross_income DECIMAL(12,4) NOT NULL,

    -- Оценка покупателя
    rating DECIMAL(3,1) NOT NULL
);