-- No file is much smaller than the last one accepted.
select file, rows, expected
from (
  select 'arrivals' as file, count(*) as rows, 173812 as expected from raw_arrivals
  union all
  select 'departures', count(*), 173775 from raw_departures
)
where rows < expected * 0.95;
