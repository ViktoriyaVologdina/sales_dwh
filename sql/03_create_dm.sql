CREATE SCHEMA IF NOT EXISTS dm;

-- Витрина общих показателей продаж

CREATE OR REPLACE VIEW dm.sales_overview AS
SELECT
    COUNT(*) AS sales_count,
    SUM(quantity) AS total_quantity,
    SUM(total) AS total_revenue,
    SUM(cogs) AS total_cogs,
    SUM(gross_income) AS total_gross_income,
    SUM(tax) AS total_tax,
    ROUND(AVG(total), 2) AS average_check,
    ROUND(AVG(rating), 2) AS average_rating
FROM dds.fact_sales;

-- Витрина продаж по филиалам

CREATE OR REPLACE VIEW dm.sales_by_branch AS
SELECT
    b.branch_id,
    b.branch_code,
    b.city,
    COUNT(*) AS sales_count,
    SUM(s.quantity) AS total_quantity,
    SUM(s.total) AS total_revenue,
    SUM(s.cogs) AS total_cogs,
    SUM(s.gross_income) AS total_gross_income,
    SUM(s.tax) AS total_tax,
    ROUND(AVG(s.total), 2) AS average_check,
    ROUND(AVG(s.rating), 2) AS average_rating
FROM dds.fact_sales AS s
JOIN dds.dim_branch AS b
    ON s.branch_id = b.branch_id
GROUP BY
    b.branch_id,
    b.branch_code,
    b.city;

    -- Витрина продаж по категориям товаров

CREATE OR REPLACE VIEW dm.sales_by_product AS
SELECT
    p.product_line_id,
    p.product_line_name,
    COUNT(*) AS sales_count,
    SUM(s.quantity) AS total_quantity,
    SUM(s.total) AS total_revenue,
    SUM(s.cogs) AS total_cogs,
    SUM(s.gross_income) AS total_gross_income,
    SUM(s.tax) AS total_tax,
    ROUND(AVG(s.total), 2) AS average_check,
    ROUND(AVG(s.rating), 2) AS average_rating
FROM dds.fact_sales AS s
JOIN dds.dim_product_line AS p
    ON s.product_line_id = p.product_line_id
GROUP BY
    p.product_line_id,
    p.product_line_name;

    -- Витрина динамики продаж

CREATE OR REPLACE VIEW dm.sales_by_date AS
SELECT
    d.date_id,
    d.full_date,
    d.year,
    d.quarter,
    d.month,
    d.day,
    d.day_of_week,
    COUNT(s.invoice_id) AS sales_count,
    COALESCE(SUM(s.quantity), 0) AS total_quantity,
    COALESCE(SUM(s.total), 0) AS total_revenue,
    COALESCE(SUM(s.cogs), 0) AS total_cogs,
    COALESCE(SUM(s.gross_income), 0) AS total_gross_income,
    COALESCE(SUM(s.tax), 0) AS total_tax,
    ROUND(AVG(s.total), 2) AS average_check,
    ROUND(AVG(s.rating), 2) AS average_rating
FROM dds.dim_date AS d
LEFT JOIN dds.fact_sales AS s
    ON d.date_id = s.date_id
GROUP BY
    d.date_id,
    d.full_date,
    d.year,
    d.quarter,
    d.month,
    d.day,
    d.day_of_week;

    -- Витрина анализа покупателей

CREATE OR REPLACE VIEW dm.sales_by_customer AS
SELECT
    c.customer_type_id,
    c.customer_type_name,
    g.gender_id,
    g.gender_name,
    COUNT(*) AS sales_count,
    SUM(s.quantity) AS total_quantity,
    SUM(s.total) AS total_revenue,
    SUM(s.cogs) AS total_cogs,
    SUM(s.gross_income) AS total_gross_income,
    SUM(s.tax) AS total_tax,
    ROUND(AVG(s.total), 2) AS average_check,
    ROUND(AVG(s.rating), 2) AS average_rating
FROM dds.fact_sales AS s
JOIN dds.dim_customer_type AS c
    ON s.customer_type_id = c.customer_type_id
JOIN dds.dim_gender AS g
    ON s.gender_id = g.gender_id
GROUP BY
    c.customer_type_id,
    c.customer_type_name,
    g.gender_id,
    g.gender_name;

    -- Витрина анализа способов оплаты

CREATE OR REPLACE VIEW dm.sales_by_payment AS
SELECT
    p.payment_method_id,
    p.payment_method_name,
    COUNT(*) AS sales_count,
    SUM(s.quantity) AS total_quantity,
    SUM(s.total) AS total_revenue,
    SUM(s.cogs) AS total_cogs,
    SUM(s.gross_income) AS total_gross_income,
    SUM(s.tax) AS total_tax,
    ROUND(AVG(s.total), 2) AS average_check,
    ROUND(AVG(s.rating), 2) AS average_rating
FROM dds.fact_sales AS s
JOIN dds.dim_payment AS p
    ON s.payment_method_id = p.payment_method_id
GROUP BY
    p.payment_method_id,
    p.payment_method_name;

-- Витрина детального анализа продаж

CREATE OR REPLACE VIEW dm.sales_detail AS
SELECT
    s.invoice_id,
    d.full_date,
    s.sale_time,
    b.branch_code,
    b.city,
    p.product_line_name,
    c.customer_type_name,
    g.gender_name,
    pm.payment_method_name,
    s.unit_price,
    s.quantity,
    s.total,
    s.cogs,
    s.tax,
    s.gross_income,
    s.rating
FROM dds.fact_sales AS s
JOIN dds.dim_date AS d
    ON s.date_id = d.date_id
JOIN dds.dim_branch AS b
    ON s.branch_id = b.branch_id
JOIN dds.dim_product_line AS p
    ON s.product_line_id = p.product_line_id
JOIN dds.dim_customer_type AS c
    ON s.customer_type_id = c.customer_type_id
JOIN dds.dim_gender AS g
    ON s.gender_id = g.gender_id
JOIN dds.dim_payment AS pm
    ON s.payment_method_id = pm.payment_method_id;