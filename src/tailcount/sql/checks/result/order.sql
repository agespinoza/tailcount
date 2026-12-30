-- No animal leaves before it arrives, or arrives again before it left.
select animal_id, arrived, departed
from stays
qualify departed < arrived
  or arrived < lag(departed) over (partition by animal_id order by arrived, departed);
