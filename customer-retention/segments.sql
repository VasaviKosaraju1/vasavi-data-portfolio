select plan, tenure_band, count(*) as customers,
       sum(churned) as churned_customers,
       round(avg(cast(churned as real)), 6) as churn_rate
from held_out
group by plan, tenure_band
order by plan, tenure_band;
