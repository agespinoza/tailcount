-- The two files share only the animal's number, and the same animal can come back many times.
-- So each animal's arrivals and departures are put in order, and a stay is an arrival whose very
-- next event is a departure. Whatever does not fit that is set aside, never guessed.
create table events as
with everything as (
  select animal_id, 'arrival' as kind, 1 as change, row, arrived as happened from arrivals
  union all
  select animal_id, 'departure', -1, row, departed from departures
), presence as (
  select
    *,
    coalesce(sum(change) over (
      partition by animal_id order by happened
      range between unbounded preceding and interval 1 second preceding
    ), 0) > 0 as was_inside
  from everything
)
select
  *,
  lag(kind) over history as previous,
  lead(kind) over history as next,
  lead(row) over history as next_row
from presence
-- Two events in the same minute: an animal that was inside left first, and then came back.
window history as (
  partition by animal_id
  order by happened, if(was_inside, change, -change), row
);

create table stays as
select
  a.animal_id,
  a.name,
  a.animal_type,
  a.row as arrival_row,
  d.row as departure_row,
  a.arrived,
  d.departed,
  d.left_on - a.arrived::date as days,
  d.outcome,
  date_diff('month', d.born, d.left_on) as age_in_months
from events e
join arrivals a on a.row = e.row
join departures d on d.row = e.next_row
where e.kind = 'arrival' and e.next = 'departure';

insert into set_aside
select
  kind || 's',
  row,
  case
    when kind = 'arrival' and next is null then 'no_departure'
    when kind = 'arrival' then 'arrived_twice'
    when previous is null then 'no_arrival'
    else 'left_twice'
  end
from events
where (kind = 'arrival' and next is distinct from 'departure')
  or (kind = 'departure' and previous is distinct from 'arrival');
