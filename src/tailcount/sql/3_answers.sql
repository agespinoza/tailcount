create view outcomes as
select
  animal_type,
  case outcome
    when 'Adoption' then 'adopted'
    when 'Return to Owner' then 'returned'
    when 'Transfer' then 'transferred'
    when 'Euthanasia' then 'euthanized'
    when 'Died' then 'died'
    else 'other'
  end as ending,
  count(*) as stays
from stays
where animal_type in ('Dog', 'Cat')
group by all;

create view waits as
select
  animal_type,
  case when age_in_months < 12 then 'young' when age_in_months < 84 then 'adult' else 'old' end as age,
  count(*) as stays,
  median(days) as days
from stays
where outcome = 'Adoption' and animal_type in ('Dog', 'Cat') and age_in_months is not null
group by all;

-- What you get by joining the two files on the animal's number, without checking anything.
-- An animal with 3 arrivals and 3 departures becomes 9 stays.
create view careless as
select
  count(*) as stays,
  count(*) filter (d.outcome_type = 'Adoption') as adoptions,
  count(*) filter (d.datetime[:19]::timestamp < a.datetime::timestamp) as left_before_arriving
from raw_arrivals a join raw_departures d using (animal_id);

create view careful as
select
  count(*) as stays,
  count(*) filter (outcome = 'Adoption') as adoptions,
  count(*) filter (departed < arrived) as left_before_arriving
from stays;
