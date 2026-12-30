-- Few rows are set aside. The real files need 0.7%; much more means that something else is wrong.
select file, reason, count(*) as rows
from set_aside
where (select count(*) from set_aside)
  > 0.02 * ((select count(*) from raw_arrivals) + (select count(*) from raw_departures))
group by all
order by rows desc;
