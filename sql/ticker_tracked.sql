-- ticker_tracked: generated from column-level grants; do not edit by hand
select
  "event_id",
  "active",
  "added_at",
  "deactivated_at",
  "ticker_event_id",
  "match_status",
  "match_method",
  "confidence",
  "matched_at",
  "last_snapshot_at",
  "last_sales_at"
from public."ticker_tracked";
