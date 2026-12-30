-- No new kind of animal or outcome. A new word could mean something the answers do not count yet.
select distinct 'outcome' as what, outcome_type as word
from raw_departures
where outcome_type not in (
  'Adoption', 'Transfer', 'Return to Owner', 'Euthanasia', 'Died', 'Rto-Adopt', 'Disposal',
  'Missing', 'Relocate', 'Stolen', 'Lost'
)
union all
select distinct 'animal', animal_type
from (select animal_type from raw_arrivals union all select animal_type from raw_departures)
where animal_type is null or animal_type not in ('Dog', 'Cat', 'Bird', 'Livestock', 'Other');
