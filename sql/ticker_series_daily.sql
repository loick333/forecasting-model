-- ticker_series_daily: generated from column-level grants; do not edit by hand
select
  "ticker_event_id",
  "source",
  "day",
  "event_id",
  "floor",
  "median",
  "p25",
  "p75",
  "floor_aip",
  "median_aip",
  "p25_aip",
  "p75_aip",
  "listings",
  "tickets",
  "currency",
  "fx_rate",
  "fx_rate_date",
  "fetched_at",
  "raw_id"
from public."ticker_series_daily";
