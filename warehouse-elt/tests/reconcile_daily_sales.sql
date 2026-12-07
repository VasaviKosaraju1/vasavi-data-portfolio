with expected as (
    select order_date, count(*) as paid_orders, sum(amount_cents) as revenue_cents
    from {{ source('raw', 'orders') }}
    where lower(trim(status)) = 'paid'
    group by order_date
)
select coalesce(e.order_date, f.order_date) as order_date
from expected e
full outer join {{ ref('fct_daily_sales') }} f on e.order_date = f.order_date
where e.order_date is null or f.order_date is null
   or e.paid_orders <> f.paid_orders or e.revenue_cents <> f.revenue_cents
