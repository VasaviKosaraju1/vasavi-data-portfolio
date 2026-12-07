select
    cast(order_id as bigint) as order_id,
    cast(order_date as date) as order_date,
    trim(customer_id) as customer_id,
    lower(trim(status)) as status,
    cast(amount_cents as bigint) as amount_cents
from {{ source('raw', 'orders') }}
