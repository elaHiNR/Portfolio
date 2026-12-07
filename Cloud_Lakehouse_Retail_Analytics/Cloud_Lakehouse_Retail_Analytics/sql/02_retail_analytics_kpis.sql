-- ============================================================================
-- Retail Analytics KPIs: Channel Performance, Gross Margin & Basket Affinity
-- Author: Dr. Helia Niroomand Rad (helia.n.rad@gmail.com)
-- ============================================================================

-- 1. Omnichannel Net Revenue & Gross Margin by Product Category
SELECT
    f.channel_id,
    p.category,
    SUM(f.quantity)                         AS total_units_sold,
    ROUND(SUM(f.net_revenue_eur), 2)        AS total_net_revenue_eur,
    ROUND(SUM(f.gross_margin_eur), 2)       AS total_gross_margin_eur,
    ROUND(SUM(f.gross_margin_eur) / NULLIF(SUM(f.net_revenue_eur), 0) * 100, 2) AS margin_pct
FROM retail_gold.fact_omnichannel_sales f
JOIN retail_gold.dim_product p
  ON f.sku_id = p.sku_id
GROUP BY f.channel_id, p.category
ORDER BY total_net_revenue_eur DESC;

-- 2. Market Basket Co-Occurrence Analysis (Frequently Bought Together)
SELECT
    a.sku_id AS sku_a,
    b.sku_id AS sku_b,
    COUNT(DISTINCT a.transaction_id) AS co_occurrence_baskets
FROM retail_gold.fact_omnichannel_sales a
JOIN retail_gold.fact_omnichannel_sales b
  ON a.transaction_id = b.transaction_id
 AND a.sku_id < b.sku_id
GROUP BY a.sku_id, b.sku_id
ORDER BY co_occurrence_baskets DESC;
