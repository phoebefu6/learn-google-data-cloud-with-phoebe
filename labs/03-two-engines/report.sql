-- Pellworth's nightly report again: sales per customer, per month. This time in SQL.
SELECT
  customer_id,
  region,
  FORMAT_TIMESTAMP('%Y-%m', ordered_at) AS month,
  COUNT(*) AS order_lines,
  SUM(DIV(quantity * price_cents * (100 - discount_percent), 100)) AS value_cents
FROM `LAKE.order_lines`
JOIN `LAKE.parts` USING (part)
JOIN `LAKE.customers` USING (customer_id)
GROUP BY customer_id, region, month
