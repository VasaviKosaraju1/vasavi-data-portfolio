select
    order_date,
    count(*) as paid_orders,
    count(distinct customer_id) as purchasing_customers,
    sum(amount_cents) as revenue_cents
from {{ ref('stg_orders') }}
where status = 'paid'
group by order_date
