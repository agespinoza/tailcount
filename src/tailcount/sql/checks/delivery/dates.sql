-- Every date can be read, and is inside the period the files cover.
select row, datetime
from (select row, datetime from raw_arrivals union all select row, datetime from raw_departures)
where coalesce(
  try_strptime(datetime[:19], '%Y-%m-%dT%H:%M:%S') not between '2013-10-01' and '2025-05-06', true
)
union all
select row, date_of_birth
from raw_departures
where date_of_birth is not null and try_strptime(date_of_birth, '%Y-%m-%d') is null;
