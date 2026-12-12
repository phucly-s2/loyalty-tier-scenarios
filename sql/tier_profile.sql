-- Tier profile for one threshold proposal (@t1, @t2, @t3) over one year of boxes
WITH customer_level AS (
  SELECT customer_id,
         COUNT(DISTINCT order_id) AS nb_boxes,
         COUNT(DISTINCT IF(items_kept = 0 AND box_number > @k, order_id, NULL)) AS nb_boxes_zero_keep,
         SUM(net_revenue) AS revenue,
         SUM(IF(items_kept = 0 AND box_number > @k, net_revenue, 0)) AS revenue_zero_keep,
         SUM(margin) AS margin,
         SUM(IF(items_kept = 0 AND box_number > @k, margin, 0)) AS margin_zero_keep
  FROM `${PROJECT}.${DATASET}.box_orders`
  WHERE order_month BETWEEN @start_month AND @end_month
  GROUP BY customer_id
)
SELECT CASE WHEN revenue >= @t3 THEN 'Tier 4' WHEN revenue >= @t2 THEN 'Tier 3' WHEN revenue >= @t1 THEN 'Tier 2' ELSE 'Tier 1' END AS tier,
       SAFE_DIVIDE(SUM(nb_boxes_zero_keep), SUM(nb_boxes)) AS pct_zero_keep,
       SAFE_DIVIDE(SUM(revenue), SUM(nb_boxes)) AS aov,
       SAFE_DIVIDE(SUM(margin), SUM(nb_boxes)) AS aom,
       SAFE_DIVIDE(SUM(revenue_zero_keep), SUM(nb_boxes_zero_keep)) AS aov_zero_keep,
       SAFE_DIVIDE(SUM(margin_zero_keep), SUM(nb_boxes_zero_keep)) AS aom_zero_keep,
       SUM(nb_boxes_zero_keep) AS nb_boxes_zero_keep,
       SUM(nb_boxes) AS nb_boxes
FROM customer_level
GROUP BY tier
ORDER BY tier;
