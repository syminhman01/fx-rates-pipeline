-- Q1. Trung bình rate theo tiền tệ 
SELECT currency,
       ROUND(AVG(rate),4) AS avg_rate,
       COUNT(*) AS days
FROM fx_rates
GROUP BY currency
ORDER BY currency;

--Q2. Min / max/ range theo tiền tệ

SELECT currency, 
    MIN(rate) AS min_rate,
    MAX(rate) AS max_rate,
    (MAX(rate) - MIN(rate)) AS range_rate,
    COUNT(*) AS days
FROM fx_rates
GROUP BY currency
ORDER BY currency;

--Q3. Biến động 1 ngày lớn nhất theo tiền tệ
SELECT DISTINCT ON (currency) 
       currency,
       date,
       daily_change_pct,
       movement
FROM fx_rates
WHERE daily_change_pct IS NOT NULL
ORDER BY currency, ABS(daily_change_pct) DESC;