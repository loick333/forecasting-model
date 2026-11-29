-- aq_listings: generated from column-level grants; do not edit by hand
select
  "listing_id",
  "aq_event_id",
  "event_id",
  "section",
  "row",
  "venue_section_id",
  "split_type",
  "stock_type",
  "instant",
  "in_hand_date",
  "face_value",
  regexp_replace(regexp_replace("notes", '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', '[email removed]', 'g'), '\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}', '[phone removed]', 'g') as "notes",
  "my_listing",
  "currency",
  "price",
  "retail_price",
  "quantity",
  "first_seen",
  "last_seen",
  "last_changed",
  "removed_at"
from public."aq_listings";
