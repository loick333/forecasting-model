Recherche Bas-Canada — Data Platform & Endpoints

Nov 20, 2026 · @Alex

Overview

The platform pulls data from 9 outside services and the venues' own websites into one PostgreSQL database. It turns that data into a read-only dashboard and a daily Discord report for ticket brokering in Canada and the US.

It answers three kinds of questions:

- Demand: which artists are gaining audience (Spotify, TikTok, YouTube, Instagram, Wikipedia, Google Trends), and which of their shows are coming up.
- Market: what the resale market looks like for those shows (prices, listings, sales across Vivid Seats, StubHub, SeatGeek, Gametime, Ticketmaster resale and AQ wholesale).
- Our business: our own listings, sales, margins, fulfilment and purchases, read from Automatiq and its point of sale, Indy.

A newer piece, the venue calendar, watches the buildings where our Favorites artists play. It flags days next to their shows that are open, possibly held, or already showing a listing nobody announced (a likely added date).

How it runs. Everything runs on one Windows PC. It uses Python 3.14, PostgreSQL, Streamlit for the dashboard, and four Windows scheduled tasks. The dashboard is reachable on the home network and at https://app.bas-canada.ca, behind Cloudflare Access. The code is in a private GitHub repository on branch master.

Endpoints

We call 10 sources. Every call reads data, except the Discord webhook, which posts our report. Keys are named by their .env variable only; no secret values appear here.

| Source | Method and endpoint | What we use it for | Auth |
|---|---|---|---|
| Ticketmaster Discovery | GET https://app.ticketmaster.com/discovery/v2/events.json | Every music event in Canada and the US: date, venue, status, price range, on-sales, presales, artists on the bill. Also every listing at Favorites' venues, 12 months ahead | apikey query parameter (TICKETMASTER_API_KEY) |
| Ticketmaster Discovery | GET /discovery/v2/venues.json | Finds a building's other Ticketmaster venue ids, once a day per building | same |
| Soundcharts | POST https://account.soundcharts.com/oauth/token | OAuth token | client id and secret |
| Soundcharts | GET https://customer.api.soundcharts.com/api/v2.9/artist/by-platform/spotify/{id} | Match a Spotify artist to Soundcharts | Bearer token |
| Soundcharts | GET /api/v2/artist/search/{name} | Match an artist by name | Bearer token |
| Soundcharts | GET /api/v2/artist/{uuid}/streaming/spotify[/listening] | Spotify monthly listeners, top cities | Bearer token |
| Soundcharts | GET /api/v2/artist/{uuid}/audience/{spotify, tiktok, youtube, instagram} | Followers per platform | Bearer token |
| Soundcharts | GET /api/v2/team/usage | Quota used | Bearer token |
| DataForSEO (Google Trends) | POST https://api.dataforseo.com/v3/keywords_data/google_trends/explore/task_post | Order a Trends query (paid) | HTTP basic (DATAFORSEO_LOGIN, DATAFORSEO_PASSWORD) |
| DataForSEO | GET .../explore/tasks_ready, GET .../explore/task_get/{id} | Collect finished queries | same |
| DataForSEO | GET .../google_trends/locations | Metro and province codes (free) | same |
| Wikimedia | GET https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/{article}/daily/{start}/{end} | Daily human page views per artist | none (contact in User-Agent) |
| Wikimedia | GET https://en.wikipedia.org/w/api.php | Match an artist to their article | none |
| Wikimedia | POST https://query.wikidata.org/sparql | Venue seat counts, Trends topic ids | none |
| Ticker | POST https://api.findticker.com/api/feed/v1/events/analytics | Resale snapshot for many events at once | Bearer token (TICKER_API_KEY) |
| Ticker | GET /events/{id}/analytics | One event: prices, listings, marketplaces | same |
| Ticker | GET /events/{id}/series/{source} | Daily price and listing series (up to 60 days back) | same |
| Ticker | GET /events/{id}/sales | Completed sales (Vivid Seats only) | same |
| Ticker | GET /events/{id}/seller-concentration | Number of different sellers on a spotted added date | same |
| Ticker | GET /search | Find a Ticker event | same |
| Ticker | GET /venues, GET /venues/{id}/schedule | A venue's listings for the days around Favorites' shows | same |
| Ticker | GET /usage | Units used (free) | same |
| Automatiq Sync | GET https://app.seatscouts.com/sync/api/orders, orders/{id} | Our sales | X-Api-Token, X-User-Id headers |
| Automatiq Sync | GET .../inventories | Our listings and marketplace sync status | same |
| Automatiq Sync | GET .../purchases, .../tickets, .../transfers | What we bought, the tickets, their transfers | same |
| Automatiq Sync | GET .../event-mapping | Automatiq's event ids | same |
| Indy (Automatiq POS) | GET https://indy.automatiq.com/api/v1/invoices, invoices/{id} | Exact cost and sale value per ticket sold | INDY_ACCESS_ID, INDY_ACCESS_TOKEN (view-only key) |
| Indy | GET .../inventories?withDeleted, .../events, .../purchases, .../lines | Listings, events and venues, purchase amounts | same |
| Indy | GET .../users/me, .../tickets | Key check, tickets | same |
| Discord | POST https://discord.com/api/webhooks/{id}/{token} | Sends the morning report | the URL is the secret |
| Cloudflare Access | GET https://{team}.cloudflareaccess.com/cdn-cgi/access/certs | Public keys to check sign-in tokens | none |
| Venue websites | GET each venue's events page, after its robots.txt | Third check that a day is really open | none |

The Automatiq and Indy clients refuse any path not on this list and any method other than GET. Indy's API documentation needs a login; our notes on it are kept in the repo.

Limits and costs

| Source | Their limit | Our cap | Cost |
|---|---|---|---|
| Ticketmaster | 5,000 calls a day, 5 a second | 3,000 a day, 1,500 a run, 4 a second | free |
| Soundcharts | 10,000 queries a month | stop at 9,000; 350 a day; 5 a second | paid plan |
| DataForSEO | pay per task | $40 a month, 400 tasks a run | about $0.0027 a task |
| Wikimedia | polite use | 1 a second (lookups), 5 a second (page views) | free |
| Ticker | 300,000 units per 30 days; 120 a minute, 10,000 an hour | 250,000 a cycle; venue calendar 20,000 a cycle; 4 a second | paid plan |
| Automatiq Sync | 100 requests a minute | 90 a minute | included |
| Indy | 30 requests a second | 5 a second | included |
| Discord | 5 messages per 2 seconds, 4,096 characters a box | paced and split | free |
| Venue websites | robots.txt | 1 request per venue a day | free |

Collection schedule

Four Windows scheduled tasks run everything. The hourly task decides what is due: a job runs when its last success is older than its interval, less 10 minutes.

| Task | Runs | What it does |
|---|---|---|
| RechercheBasCanada-TicketmasterHourly | every hour | Runs flows/run_hourly.py: every collector that is due, then the morning report from 07:00 |
| RechercheBasCanada-SyncQuick | every 15 minutes | Automatiq orders, purchases, tickets, transfers; then recent Indy invoices |
| RechercheBasCanada-Dashboard | at boot, restarts if it stops | The Streamlit dashboard on port 8501 |
| RechercheBasCanada-NightlyBackup | 03:00 | Encrypted database backup |

| Data | How often | Worst-case age |
|---|---|---|
| Ticketmaster events, next 14 days | every 4 h | about 5 h |
| Ticketmaster events, 365 days ahead | every 12 h | about 13 h |
| Soundcharts audience | cycle every 6 h; each artist every 3 or 7 days | about 7 days |
| Google Trends | hourly for artists due: national daily, metros every 3 days | about 3 days (paused on 2026-11-18) |
| Wikipedia page views | hourly, 10-minute time box; each artist after 20 h | 1 to 2 days |
| Venue seat counts (Wikidata) | weekly | 1 week |
| Ticker snapshot and sales | daily | about 1 day |
| Ticker pre-show archive | every hour (2 days and a few hours before each show) | n/a |
| Automatiq orders, purchases, tickets | every 15 min and hourly | about 15 min |
| Automatiq listings | every 6 h | about 6 h |
| Indy invoices | recent every 15 min; last 120 days hourly; all daily | about 15 min |
| Venue calendar, Ticketmaster | every hour (job ticketmaster_venue_calendar) | about 1 h |
| Venue calendar, Ticker | every hour, capped in units (job venue_calendar_ticker) | about 1 h |
| Venue websites | daily (job venue_site_check) | about 1 day |
| Morning report | once a day, first run after 07:00 Toronto time, never after 14:00 | n/a |

Three rules apply to every job. Each provider has a pause switch on the dashboard's API usage page, and a paused API is never called. A tick starts no optional job after 25 minutes. Every run is recorded in the job_runs table, with its status and request count. The dashboard's Refresh data now button runs everything at once, with the same limits.

Database

One PostgreSQL database on the same PC holds 47 tables, defined in db/schema.sql. The dashboard reads it through a read-only connection. Tests run against a separate copy, <database>_test.

| Area | Tables | What they hold |
|---|---|---|
| Events and artists | events, venues, performers, event_performers, id_mapping, match_attempts | Ticketmaster events, venues and artists, and how each is matched across sources |
| Demand signals | signals, signal_momentum, performer_tiers, favorite_artists, monitor_overrides | Daily audience numbers per artist and platform, 1/7/28-day changes, which artists are watched |
| Google Trends | trends_tasks, trends_locations, trends_artist_state | Paid Trends queries, metro codes, what is due |
| Resale market (Ticker) | ticker_tracked, ticker_snapshots, ticker_series_daily, ticker_sales, ticker_archive_log, ticker_backfill_log, ticker_cycle, ticker_raw | Prices, listings and sales per event, plus untouched copies of every paid answer |
| Our business (Automatiq) | sync_orders, sync_inventories, sync_purchases, sync_tickets, sync_order_tickets, sync_state | Our orders, listings, purchases, tickets |
| Our business (Indy) | indy_invoices, indy_invoice_lines, indy_sold_tickets, indy_inventories, indy_purchases, indy_purchase_lines, indy_events, indy_venues, indy_state | Point-of-sale costs, sale values, listings, purchases |
| Venue calendar | venue_cal_venues, venue_cal_events, venue_cal_checks, venue_cal_spotted | Favorites' buildings, every listing there, which days each source checked, and spotted added dates |
| Operations | job_runs, api_usage, api_pauses, refresh_state, raw_responses, trusted_devices | Every job run, API spend, pause switches, remembered sign-in devices (hashed) |

The data has a few traps. Event times are stored in UTC, with the venue's time zone alongside. Prices stay in the event's own currency (CAD or USD) and are never converted. Ticker keeps before-fee and all-in prices in separate columns; AQ wholesale prices are before fees.

Buyer, billing and barcode fields are encrypted, and deleted 12 months after the event. Indy barcodes, payment references and customer ids are never stored.

Dashboard

The dashboard has 8 menu pages and 3 utility pages, all read-only. Sign-in uses Cloudflare Access on the public site and a password on the home network.

| Page | What it shows |
|---|---|
| Events | Search by artist, city, dates and status. Each event shows days until, status, price history, and the artist's audience panel (Spotify, TikTok, YouTube, Instagram, Wikipedia, Google Trends with 1/7/28-day changes) |
| Artists | Artist profiles: audience cards, upcoming events, next sale, and possible added dates next to each show |
| Venues | A month calendar for each building where a Favorites artist plays, in the venue's local time, with a status per day |
| Top movers | Artists with upcoming events ranked by 7-day change per signal, with a minimum audience |
| Inventory | Our listings: event, seats, quantity, cost, price, marketplace sync status and errors (Indy first, then Automatiq) |
| Sales | Our orders: date, event, venue, event date, quantity, total, cost, margin, margin %, days held, fulfilment status |
| Fulfillment | Every sale by event date, with Automatiq's order status and a combined "where it stands" (Fulfilled, Problem, Retransfer needed, Transfer sent, Pending) |
| Purchases | What we paid, when, payment status; cancelled or postponed events flagged |
| API usage (utility) | Calls, units and spend per provider, and the pause switches |
| Data Sources (utility) | Every source, its key name, last and next refresh |
| Data health (utility) | Health checks in tables |

Margin is the order total minus ticket cost, before marketplace fees. The cost comes from Indy's invoice first; until Indy has the invoice, it falls back to Automatiq's tickets, purchases and seat match.

Venue calendar and added dates

The venue calendar gives every day at a Favorites venue one status, from three sources: Ticketmaster first, then Ticker, then the venue's own events page. It covers 12 months ahead, in the venue's local time.

Day statuses, in order of precedence

- Booked: a real show of any type, matinees included. Add-ons (Parking, Suite Reservation, Upgrade, Venue Tour, Gift Card, Deposit, Ticketmaster's own add-on categories) are excluded only on exact names. TBD, cancelled and postponed listings don't book a day. When unsure, a listing counts as booked.
- Possible hold: a home team may need the day. A tenant is a team with 8 or more home games listed. Its league's playoff window, and any season window with no home games listed yet, are holds.
- Unlikely – late film (Sphere only): no show, but the last film starts after 14:00 and before 18:00.
- Open – confirmed: Ticketmaster, Ticker and the venue's own page all list nothing.
- Open – not verified on venue site: Ticketmaster and Ticker list nothing, but the venue's page can't be read (robots.txt forbids it, a script draws it, or the site doesn't answer).
- Open – unconfirmed: only Ticketmaster was checked.
- Not checked.

"Open" means nothing is announced, not that the room is free. Private events, holds and setup days aren't published anywhere.

Sphere. Its own films (The Wizard of Oz at Sphere, Postcard from Earth) book a day only from 18:00. The 14:00 limit for "Unlikely – late film" comes from Sphere's 80 concert nights in the calendar on 2026-11-19. On those nights the last film started at 11:00 (20 nights), 13:45 (12), 14:00 (19), or 17:00 once (New Year's Eve, before a 22:00 show).

One building, many ids. All Ticketmaster and Ticker ids for the same building are merged, within a set distance. Exceptions are kept out by hand, such as Radio City's tour product, the T-Mobile Zone and the Berkeley Greek. Shows sold only on a venue's site are entered by hand, such as Red Rocks' Christmas in Color and Sphere's F1 Afterparty on Nov 21.

Flags next to an artist's shows

For the day before and after each Favorites show (1 day by default, up to 3), the artist page shows:

- Added date spotted: the artist is already listed that day by a source other than Ticketmaster. It shows the marketplaces, sellers, tickets, listings, the date first seen and a link.
- Possible added date: the day is open, with its open status and a link to the venue's page when it couldn't be verified.
- Possible hold (grey): for example, a possible playoff hold.

A day booked by anything else is never flagged, and neither is an "Unlikely – late film" day. A spotted date on a late-film day is still shown, with "only a late show would fit".

Strength of a spotted added date

| Strength | Rule |
|---|---|
| Confirmed | Ticketmaster lists the artist that day |
| Likely real | 2 or more different sellers, a primary on-sale or presale date, or the venue's own page lists the artist that day |
| Likely speculative | anything else: one seller, or one listing copied across marketplaces, and no on-sale date |

It is re-read daily and only moves up. Seller counts come from Ticker's seller-concentration: 1 unit per spotted listing a day, plus 1 for its analytics.

Hand check, 2026-11-19

We checked 23 open days against the venues' own pages:

- 7 matched.
- 1 was wrong: Red Rocks, Nov 27, Christmas in Color. It is now fixed.
- 15 couldn't be verified, because the page couldn't be read: Sphere, MGM Music Hall, Radio City, Mullett Arena, Greek Theatre, Scotiabank Arena and Rogers Arena.

Morning report

A Discord report goes out once a day, in the first hourly run after 07:00 Toronto time. It is never sent after 14:00 or twice in a day, and a failed send is retried the next hour.

- Health: overall status, last backup, failed jobs in 24 h, Ticketmaster calls, Soundcharts queries and Trends spend this month.
- Top 5 risers and fallers over 7 days, among artists with an event in the next 60 days:
- Spotify monthly listeners, minimum 100,000.
- Google Trends US and Canada, minimum score 15.
- Wikipedia views, minimum 1,000 a day.
- The minimum must hold now and a week ago.
- Status changes in 24 h: cancelled, postponed or rescheduled, off sale.
- Price moves: one net change per event over 24 h, for events 5 to 30 days away, 1% or more.
- Watchlist artists playing in the next 14 days: the 15 with the strongest 7-day Spotify momentum.
- Added dates: new and newly confirmed spotted dates since the last report actually sent. Each line gives the artist, venue, date, strength, and the listing and calendar links.

Rules and safeguards

- Read-only: Automatiq and Indy are GET only, and their clients refuse any other method or path. The dashboard's database connection is read-only, and writes are refused.
- Budgets: every paid API has a cap below its provider's limit (see Limits and costs) and a pause switch. A Google Trends task is never posted twice.
- Raw copies: every paid Ticker answer is kept untouched in ticker_raw.
- Personal data: buyer, billing and barcode fields are encrypted and deleted 12 months after the event. Email addresses in listing notes are blanked. Indy barcodes, payment references and customer ids are never stored.
- Secrets: keys live only in .env, which is never committed. There is no .env.example; the repo's docs/DATA_SOURCES.md lists the key names.
- Sign-in: Cloudflare Access with a one-time PIN on the public site; the token's signature is checked against Cloudflare's keys. Otherwise a password, with lock-out after repeated failed tries.
- Venue websites: robots.txt is obeyed, with a generic user agent and one request per venue a day.
- Backups: nightly at 03:00, encrypted.
- Tests: 31 test suites, run with python -m tests.run_all against the test database. All 31 passed on 2026-11-19.

Open items and known limits

- ☐ Hand-check 6 flag days whose venue page can't be read: MGM Music Hall Apr 19; Radio City Apr 21 and Apr 23; Mullett Arena Apr 30 and May 2; Greek Theatre May 2.

What the data can't yet tell us:

- Ticker market data is stored, but no dashboard page shows it yet, apart from the venue calendar.
- Ticker sales history comes from Vivid Seats only, and daily series go back at most 60 days. A show can't be read 2 hours after it starts.
- Ticketmaster prices are its published minimum and maximum. The API doesn't say whether fees are included.
- Google Trends is relative (0 to 100 within an 84-day window), so compare shapes and % changes, never levels between charts. It was paused on 2026-11-18.
- Wikipedia is English only, and most small acts have no article.
- An artist's own website isn't read; there is no source for it.
