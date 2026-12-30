-- The arrival and the departure of a stay are of the same animal.
select s.animal_id, a.animal_type as arrived_as, d.animal_type as left_as
from stays s
join raw_arrivals a on a.row = s.arrival_row
join raw_departures d on d.row = s.departure_row
where a.animal_id <> d.animal_id or a.animal_type <> d.animal_type;
