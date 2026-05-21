-- ============================================================
-- E-commerce Sales Analytics — SQL Queries
-- Compatible with PostgreSQL / SQLite
-- ============================================================

-- ── 1. Monthly Revenue vs Previous Year ─────────────────────
SELECT
    DATE_TRUNC('month', order_date)   AS month,
    SUM(total_amount)                 AS revenue,
    COUNT(*)                          AS orders,
    ROUND(AVG(total_amount), 2)       AS avg_order_value
FROM orders
WHERE status IN ('Delivered', 'Shipped')
GROUP BY 1
ORDER BY 1;

-- ── 2. Category Revenue & Margin ────────────────────────────
SELECT
    p.category,
    ROUND(SUM(oi.line_total), 2)                         AS gross_revenue,
    SUM(oi.qty)                                          AS total_units,
    ROUND(AVG(p.gross_margin) * 100, 1)                  AS avg_margin_pct,
    ROUND(SUM(oi.line_total) / SUM(SUM(oi.line_total))
          OVER () * 100, 1)                              AS revenue_share_pct
FROM order_items oi
JOIN products p  ON oi.product_id  = p.product_id
JOIN orders   o  ON oi.order_id    = o.order_id
WHERE o.status IN ('Delivered', 'Shipped')
GROUP BY p.category
ORDER BY gross_revenue DESC;

-- ── 3. Top 10 Products by Revenue ───────────────────────────
SELECT
    p.product_name,
    p.category,
    ROUND(SUM(oi.line_total), 2)  AS revenue,
    SUM(oi.qty)                   AS units_sold,
    ROUND(AVG(p.gross_margin)*100,1) AS margin_pct
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN orders   o ON oi.order_id   = o.order_id
WHERE o.status IN ('Delivered', 'Shipped')
GROUP BY p.product_id, p.product_name, p.category
ORDER BY revenue DESC
LIMIT 10;

-- ── 4. Customer Cohort Retention ─────────────────────────────
WITH first_orders AS (
    SELECT
        customer_id,
        DATE_TRUNC('month', MIN(order_date)) AS cohort_month
    FROM orders
    WHERE status IN ('Delivered', 'Shipped')
    GROUP BY customer_id
),
order_months AS (
    SELECT
        o.customer_id,
        f.cohort_month,
        DATE_TRUNC('month', o.order_date) AS order_month
    FROM orders o
    JOIN first_orders f ON o.customer_id = f.customer_id
    WHERE o.status IN ('Delivered', 'Shipped')
)
SELECT
    cohort_month,
    EXTRACT(YEAR FROM AGE(order_month, cohort_month)) * 12
    + EXTRACT(MONTH FROM AGE(order_month, cohort_month)) AS months_since_first,
    COUNT(DISTINCT customer_id) AS customers
FROM order_months
GROUP BY 1, 2
ORDER BY 1, 2;

-- ── 5. Channel Performance ───────────────────────────────────
SELECT
    channel,
    COUNT(*)                        AS orders,
    ROUND(SUM(total_amount), 2)     AS revenue,
    ROUND(AVG(total_amount), 2)     AS avg_order_value,
    ROUND(SUM(discount), 2)         AS total_discounts
FROM orders
WHERE status IN ('Delivered', 'Shipped')
GROUP BY channel
ORDER BY revenue DESC;

-- ── 6. RFM Segmentation ──────────────────────────────────────
WITH rfm_base AS (
    SELECT
        customer_id,
        MAX(order_date)                                             AS last_order,
        COUNT(*)                                                    AS frequency,
        SUM(total_amount)                                           AS monetary,
        CURRENT_DATE - MAX(order_date)::date                       AS recency_days
    FROM orders
    WHERE status IN ('Delivered', 'Shipped')
    GROUP BY customer_id
),
rfm_scores AS (
    SELECT *,
        NTILE(5) OVER (ORDER BY recency_days DESC)  AS r_score,
        NTILE(5) OVER (ORDER BY frequency)           AS f_score,
        NTILE(5) OVER (ORDER BY monetary)            AS m_score
    FROM rfm_base
)
SELECT
    customer_id, recency_days, frequency, ROUND(monetary,2),
    r_score, f_score, m_score,
    (r_score + f_score + m_score)                   AS rfm_total,
    CASE
        WHEN r_score >= 4 AND f_score >= 4          THEN 'Champions'
        WHEN r_score >= 3 AND f_score >= 3          THEN 'Loyal'
        WHEN r_score >= 4 AND f_score <= 2          THEN 'New Customers'
        WHEN r_score <= 2 AND f_score >= 3          THEN 'At Risk'
        ELSE 'Needs Attention'
    END AS rfm_segment
FROM rfm_scores
ORDER BY rfm_total DESC;

-- ── 7. Payment Method Mix ────────────────────────────────────
SELECT
    payment_method,
    COUNT(*)                        AS orders,
    ROUND(AVG(total_amount), 2)     AS avg_order_value,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1) AS pct_of_orders
FROM orders
GROUP BY payment_method
ORDER BY orders DESC;
