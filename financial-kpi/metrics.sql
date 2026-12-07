with monthly as (
    select substr(order_date, 1, 7) || '-01' as month,
           region,
           count(*) as orders,
           sum(gross_cents) as gross_cents,
           sum(refund_cents) as refund_cents,
           sum(cost_cents) as cost_cents
    from orders
    group by 1, 2
)
select *, gross_cents - refund_cents as net_cents,
       gross_cents - refund_cents - cost_cents as profit_cents
from monthly
order by month, region;
