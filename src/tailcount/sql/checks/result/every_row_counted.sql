-- Every row received is in exactly one place: in one stay, or set aside for one reason.
with received as (
  select 'arrivals' as file, row from raw_arrivals
  union all
  select 'departures', row from raw_departures
), placed as (
  select 'arrivals' as file, arrival_row as row from stays
  union all
  select 'departures', departure_row from stays
  union all
  select file, row from set_aside
)
select file, row, count(placed.row) as places
from received left join placed using (file, row)
group by all
having places <> 1;
