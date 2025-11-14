-- Customer order summary with payment status
SELECT
    c.first_name || ' ' || c.last_name AS customer_name,
    o.order_id,
    DATE(o.order_date) AS order_date,
    COUNT(oi.order_item_id) AS line_count,
    SUM(oi.quantity) AS total_items,
    SUM(oi.line_total) AS merchandise_total,
    o.total_amount,
    COALESCE(pay.status, 'unpaid') AS payment_status
FROM orders AS o
JOIN customers AS c ON c.customer_id = o.customer_id
JOIN order_items AS oi ON oi.order_id = o.order_id
JOIN products AS p ON p.product_id = oi.product_id
LEFT JOIN payments AS pay ON pay.order_id = o.order_id
GROUP BY
    c.customer_id,
    o.order_id,
    o.order_date,
    o.total_amount,
    pay.status
ORDER BY o.order_date DESC, o.order_id DESC;
