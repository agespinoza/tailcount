-- Every row has an animal number: the letter A and six digits.
select row, animal_id from raw_arrivals where not coalesce(regexp_full_match(animal_id, 'A\d{6}'), false)
union all
select row, animal_id from raw_departures where not coalesce(regexp_full_match(animal_id, 'A\d{6}'), false);
