select order_id from {{ ref('stg_orders') }}
where amount_cents < 0 or trim(customer_id) = ''
