-- events: generated from column-level grants; do not edit by hand
select
  "id",
  "name",
  "event_date",
  "venue_id",
  "performer_id",
  "status",
  "created_at",
  "onsale_start",
  "onsale_end",
  "price_min",
  "price_max",
  "currency",
  "url",
  "updated_at",
  "timezone",
  "presales"::text as "presales"
from public."events";
