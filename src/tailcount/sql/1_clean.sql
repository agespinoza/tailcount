-- Every correction and every row left out is written down here, next to the row it came from.
create table changes (file text, row bigint, rule text, before text, after text);
create table set_aside (file text, row bigint, reason text);

-- The same row more than once: keep the first.
insert into set_aside
select 'arrivals', row, 'repeated'
from raw_arrivals
qualify row_number() over (
  partition by animal_id, name, datetime, intake_type, intake_condition, animal_type,
    sex_upon_intake, breed, color
  order by row
) > 1;

insert into set_aside
select 'departures', row, 'repeated'
from raw_departures
qualify row_number() over (
  partition by animal_id, date_of_birth, name, datetime, outcome_type, outcome_subtype,
    animal_type, sex_upon_outcome, breed, color
  order by row
) > 1;

create table arrivals as
select
  row,
  animal_id,
  nullif(name, animal_id) as name,
  animal_type,
  datetime::timestamp as arrived
from raw_arrivals
where row not in (select row from set_aside where file = 'arrivals');

-- A departure at exactly 00:00:00 lost its time. Taken literally, an animal that came and went on
-- the same day would leave before it arrived. Only its day is known, so it goes last in that day.
-- The time zone some of these rows carry (-05:00) is ignored: it is there in winter too, when
-- Austin is at -06:00.
create table departures as
select
  row,
  animal_id,
  animal_type,
  outcome_type as outcome,
  datetime[:10]::date as left_on,
  datetime[12:19] = '00:00:00' as day_only,
  if(day_only, left_on + time '23:59:59', datetime[:19]::timestamp) as departed,
  if(date_of_birth::date > left_on, null, date_of_birth::date) as born
from raw_departures
where row not in (select row from set_aside where file = 'departures');

insert into changes
select 'arrivals', row, 'name_is_number', raw.name, null
from arrivals join raw_arrivals raw using (row)
where raw.name = raw.animal_id;

insert into changes
select 'departures', row, 'time_lost', raw.datetime, left_on::text
from departures join raw_departures raw using (row)
where day_only;

insert into changes
select 'departures', row, 'born_after_leaving', raw.date_of_birth, null
from departures join raw_departures raw using (row)
where raw.date_of_birth is not null and born is null;
