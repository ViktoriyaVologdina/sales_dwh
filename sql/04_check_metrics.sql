-- 1. Основные показатели продаж из DDS

SELECT
    COUNT(*) AS sales_count,
    SUM(quantity) AS total_quantity,
    SUM(total) AS total_revenue,
    SUM(cogs) AS total_cogs,
    SUM(tax) AS total_tax,
    SUM(gross_income) AS total_gross_income,
    ROUND(AVG(total), 2) AS average_check,
    ROUND(AVG(rating), 2) AS average_rating
FROM dds.fact_sales;

-- 2. Проверка витрины общих показателей

SELECT * FROM dm.sales_overview;

-- 3. Проверка продаж по филиалам

SELECT
    b.branch_code,
    b.city,
    COUNT(*) AS sales_count,
    SUM(s.total) AS total_revenue
FROM dds.fact_sales AS s
JOIN dds.dim_branch AS b
    ON s.branch_id = b.branch_id
GROUP BY b.branch_code, b.city
ORDER BY b.branch_code;

-- 4. Сравнение с витриной продаж по филиалам

SELECT * FROM dm.sales_by_branch
ORDER BY branch_code;